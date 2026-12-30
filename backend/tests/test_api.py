import os

os.environ["DATABASE_URL"] = "sqlite:///./test_donepacking.db"
os.environ["JWT_SECRET"] = "test-secret-key-at-least-32-characters-long"
os.environ["ADMIN_EMAIL"] = "admin@donepacking.app"
os.environ["ADMIN_PASSWORD"] = "TestAdminPass123!"
os.environ["ADMIN_PORTAL_SLUG"] = "ops-secret99x"
os.environ["ALLOW_PUBLIC_SIGNUP"] = "false"

from fastapi.testclient import TestClient
import pytest

from app.database import Base, engine
from app.main import (
    _FEEDBACK_RATE_BUCKETS,
    _LOGIN_RATE_BUCKETS,
    _REGISTER_RATE_BUCKETS,
    app,
)


@pytest.fixture(autouse=True)
def setup_db():
    _LOGIN_RATE_BUCKETS.clear()
    _REGISTER_RATE_BUCKETS.clear()
    _FEEDBACK_RATE_BUCKETS.clear()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    _LOGIN_RATE_BUCKETS.clear()
    _REGISTER_RATE_BUCKETS.clear()
    _FEEDBACK_RATE_BUCKETS.clear()
    Base.metadata.drop_all(bind=engine)


def test_full_multi_user_and_master_list_workflow():
    with TestClient(app) as client:
        # 1. Health check includes live DB status and engine
        res = client.get("/api/health")
        assert res.status_code == 200
        health_json = res.json()
        assert health_json["status"] == "ok"
        assert health_json["db_connected"] is True
        assert health_json["db_engine"] in ("SQLite (Local)", "PostgreSQL")

        # 2. Public signup is disabled by default
        reg = client.post(
            "/api/auth/register",
            json={"email": "outsider@example.com", "password": "Password123!", "display_name": "Outsider"},
        )
        assert reg.status_code == 403

        # 2.5 Unauthenticated probes to obvious admin URLs and real secret slug ALL return 404
        for probe in ("/admin", "/admin.html", "/ops_console.html", "/ops-secret99x", "/api/admin/users", "/api/internal/ops-secret99x/telemetry"):
            assert client.get(probe).status_code == 404
        assert client.get("/api/auth/me").json()["admin_portal_path"] is None

        # 3. Admin login succeeds and receives secret admin_portal_path
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200
        assert login.json()["role"] == "admin"

        me = client.get("/api/auth/me").json()
        assert me["admin_portal_path"] == "/ops-secret99x"

        # Secret portal HTML & telemetry work for Admin; obvious /admin.html & wrong slug still 404
        portal_res = client.get("/ops-secret99x")
        assert portal_res.status_code == 200
        assert "noindex" in portal_res.headers.get("x-robots-tag", "")
        assert client.get("/admin.html").status_code == 404
        assert client.get("/ops-wrongslug").status_code == 404

        # 4. Starter workspace includes 1 Personal Master List (43 items) + 1 linked Active Trip
        masters = client.get("/api/master-lists").json()
        assert len(masters) == 1
        assert masters[0]["item_count"] == 43

        trips = client.get("/api/trips").json()
        assert len(trips) == 1
        trip_id = trips[0]["id"]
        assert trips[0]["progress"]["total"] == 43
        assert trips[0]["source_master_list_id"] == masters[0]["id"]

        # 5. Composable Preset Library: public catalog excludes owner's private 43-item list
        catalog = client.get("/api/presets/catalog?lang=en").json()
        activity_ids = [a["id"] for a in catalog["activities"]]
        assert len(activity_ids) == 19
        assert "general_vacation" in activity_ids
        assert "pool_day" in activity_ids and "er_gobag" in activity_ids
        assert "classic_43" not in activity_ids

        preview = client.post(
            "/api/presets/preview",
            json={
                "activity": "ski",
                "gender": "female",
                "age_group": "senior",
                "with_kids": True,
                "lang": "en",
            },
        )
        assert preview.status_code == 200
        preview_json = preview.json()
        assert preview_json["total_items"] > 35
        layers = {it["layer"] for it in preview_json["items"]}
        assert {"core", "ski", "female", "senior", "kids"}.issubset(layers)

        # 6. Fork composed Ski preset (excluding 1 unchecked item) into a Personal Master List + launch Ski Trip #1
        fork = client.post(
            "/api/master-lists/from-presets",
            json={
                "activity": "ski",
                "gender": "male",
                "age_group": "adult",
                "with_kids": False,
                "lang": "en",
                "title": "My Personal Ski List",
                "excluded_keys": ["ski_action_cam"],
                "also_start_trip": True,
                "trip_title": "Les Arcs Ski Jan 2027",
                "trip_destination": "France",
            },
        )
        assert fork.status_code == 201
        ski_master_id = fork.json()["master_list"]["id"]
        ski_trip_1_id = fork.json()["trip"]["id"]
        initial_master_count = fork.json()["master_list"]["item_count"]
        assert fork.json()["trip"]["source_master_list_id"] == ski_master_id
        assert not any(i["preset_key"] == "ski_action_cam" for i in fork.json()["master_list"]["items"])

        # 6.5 Reorder Master List items and verify persisted order
        orig_ids = [i["id"] for i in fork.json()["master_list"]["items"]]
        swapped_ids = [orig_ids[1], orig_ids[0], *orig_ids[2:]]
        reorder = client.put(f"/api/master-lists/{ski_master_id}/reorder", json={"item_ids": swapped_ids})
        assert reorder.status_code == 200
        assert [i["id"] for i in reorder.json()["items"][:2]] == [orig_ids[1], orig_ids[0]]

        # 7. Smart Sync-Back + Pre-Trip Errand Micro-Tag (to_buy / laundry)
        added = client.post(
            f"/api/trips/{ski_trip_1_id}/items",
            json={
                "text": "Custom Ski Boots Bag",
                "category": "flight",
                "note": "Checked luggage",
                "errand_tag": "to_buy",
                "sync_to_master": True,
            },
        )
        assert added.status_code == 201
        added_item_id = added.json()["id"]
        assert added.json()["errand_tag"] == "to_buy"

        # Toggle errand_tag to laundry, then clear, then verify packing auto-clears errand_tag
        p_laun = client.patch(f"/api/items/{added_item_id}", json={"errand_tag": "laundry"})
        assert p_laun.status_code == 200 and p_laun.json()["errand_tag"] == "laundry"
        p_pack = client.patch(f"/api/items/{added_item_id}", json={"status": "packed"})
        assert p_pack.status_code == 200 and p_pack.json()["errand_tag"] is None

        updated_master = client.get(f"/api/master-lists/{ski_master_id}").json()
        assert updated_master["item_count"] == initial_master_count + 1
        assert any(i["text"] == "Custom Ski Boots Bag" for i in updated_master["items"])

        # Deleting with sync_to_master=true removes it from both Trip and Master List
        del_res = client.delete(f"/api/items/{added_item_id}?sync_to_master=true")
        assert del_res.status_code == 204
        assert client.get(f"/api/master-lists/{ski_master_id}").json()["item_count"] == initial_master_count

        # 7.5 Hotel & External Laundry Return Verification (3-step workflow, short-count flag, Next-Hotel carryover)
        t1_sample_item = client.get(f"/api/trips/{ski_trip_1_id}").json()["items"][0]
        batch_out = client.post(
            f"/api/trips/{ski_trip_1_id}/laundry-batches",
            json={
                "source_type": "external",
                "vendor_name": "Chamonix Express Wash",
                "ticket_number": "#402",
                "expected_timezone": "Europe/Paris",
                "expected_count": 6,
                "payment_status": "pay_on_pickup",
                "notes": "Main street next to bakery",
                "linked_items": [{"item_id": t1_sample_item["id"], "qty_sent": 2}],
            },
        )
        assert batch_out.status_code == 201
        b1_id = batch_out.json()["id"]
        assert batch_out.json()["status"] == "out"
        assert batch_out.json()["expected_timezone"] == "Europe/Paris"
        assert len(batch_out.json()["linked_items"]) == 1

        # Quick Paid settlement toggle
        b1_paid = client.patch(f"/api/laundry-batches/{b1_id}", json={"payment_status": "paid"})
        assert b1_paid.status_code == 200 and b1_paid.json()["payment_status"] == "paid"

        batch_hotel = client.post(
            f"/api/trips/{ski_trip_1_id}/laundry-batches",
            json={
                "source_type": "hotel",
                "vendor_name": "Front Desk",
                "ticket_number": "#105",
                "expected_count": 3,
                "payment_status": "room_folio",
            },
        )
        assert batch_hotel.status_code == 201
        b2_id = batch_hotel.json()["id"]

        # Verify short-count flagging (5 of 6 returned -> is_short_count=True)
        b1_ret = client.patch(
            f"/api/laundry-batches/{b1_id}",
            json={"status": "returned", "returned_count": 5},
        )
        assert b1_ret.status_code == 200
        assert b1_ret.json()["is_short_count"] is True

        # Verify second batch reaches verified_packed
        b2_packed = client.patch(
            f"/api/laundry-batches/{b2_id}",
            json={"status": "verified_packed", "returned_count": 3},
        )
        assert b2_packed.status_code == 200
        assert b2_packed.json()["is_short_count"] is False

        # Next-Hotel sweep restart archives verified_packed (#105) while carrying over unverified (#402)
        nh = client.post(f"/api/trips/{ski_trip_1_id}/laundry-batches/next-hotel")
        assert nh.status_code == 200
        assert nh.json()["archived_count"] == 1
        assert nh.json()["carried_over_count"] == 1
        assert len(nh.json()["batches"]) == 1
        assert nh.json()["batches"][0]["id"] == b1_id

        # Trip detail embeds active laundry_batches for Active Trip "Out for Laundry" badges
        trip_detail = client.get(f"/api/trips/{ski_trip_1_id}").json()
        assert len(trip_detail["laundry_batches"]) == 1
        assert trip_detail["laundry_batches"][0]["ticket_number"] == "#402"

        # 8. Launch Ski Trip #2 from Personal Master List & trigger Behavioral Pruning Suggestion
        ski_trip_2 = client.post(
            f"/api/master-lists/{ski_master_id}/create-trip",
            json={"title": "Val Thorens Ski Feb 2028", "destination": "France"},
        )
        assert ski_trip_2.status_code == 201
        ski_trip_2_id = ski_trip_2.json()["id"]

        # Skip the same item ("Ski helmet...") across BOTH Ski trips
        t1_items = client.get(f"/api/trips/{ski_trip_1_id}").json()["items"]
        t2_items = client.get(f"/api/trips/{ski_trip_2_id}").json()["items"]
        helmet_1 = next(i for i in t1_items if i["preset_key"] == "ski_helmet")
        helmet_2 = next(i for i in t2_items if i["preset_key"] == "ski_helmet")

        assert client.patch(f"/api/items/{helmet_1['id']}", json={"status": "skipped"}).status_code == 200
        assert client.patch(f"/api/items/{helmet_2['id']}", json={"status": "skipped"}).status_code == 200

        stats = client.get("/api/stats").json()
        assert stats["total_master_lists"] == 2
        assert len(stats["pruning_suggestions"]) >= 1
        helmet_hint = next(p for p in stats["pruning_suggestions"] if p["text"] == helmet_1["text"])
        assert helmet_hint["skip_count"] == 2
        assert helmet_hint["master_list_id"] == ski_master_id

        # 1-click prune from Master List
        prune = client.post(
            "/api/stats/prune-from-master",
            json={"master_list_id": ski_master_id, "item_text": helmet_1["text"]},
        )
        assert prune.status_code == 200
        assert prune.json()["removed"] == 1

        # 9. Preferences update including preferred language (he / ru / en)
        pref = client.patch("/api/users/me/preferences", json={"language": "ru", "dark_mode": True})
        assert pref.status_code == 200
        assert pref.json()["preferences"]["language"] == "ru"
        assert pref.json()["preferences"]["dark_mode"] is True

        # 10. Multi-user isolation & private ops telemetry
        new_user = client.post(
            "/api/internal/ops-secret99x/users",
            json={
                "email": "family@packme.dev",
                "password": "FamilyPass123!",
                "display_name": "Family Member",
                "role": "user",
            },
        )
        assert new_user.status_code == 201

        telemetry = client.get("/api/internal/ops-secret99x/telemetry")
        assert telemetry.status_code == 200
        t_data = telemetry.json()
        assert t_data["total_users"] == 2
        assert t_data["dark_mode_users"] == 1
        assert t_data["active_users_24h"] >= 1
        assert t_data["total_trips"] >= 3
        assert len(t_data["daily_activity_14d"]) == 14
        assert len(t_data["users"]) == 2
        admin_row = next(u for u in t_data["users"] if u["role"] == "admin")
        assert admin_row["last_login_at"] is not None
        assert admin_row["last_login_at"].endswith("Z") or "+" in admin_row["last_login_at"]

        # Guardrail: cannot demote or disable the last enabled Admin account
        demote_res = client.patch(
            f"/api/internal/ops-secret99x/users/{admin_row['id']}",
            json={"role": "user"},
        )
        assert demote_res.status_code == 400
        disable_res = client.patch(
            f"/api/internal/ops-secret99x/users/{admin_row['id']}",
            json={"is_active": False},
        )
        assert disable_res.status_code == 400

        client.post("/api/auth/logout")
        login2 = client.post(
            "/api/auth/login",
            json={"email": "family@packme.dev", "password": "FamilyPass123!"},
        )
        assert login2.status_code == 200
        # Non-admin user gets admin_portal_path=None and 404 on secret portal & telemetry API
        assert client.get("/api/auth/me").json()["admin_portal_path"] is None
        assert client.get("/ops-secret99x").status_code == 404
        assert client.get("/api/internal/ops-secret99x/telemetry").status_code == 404
        assert client.get("/api/internal/ops-secret99x/users").status_code == 404

        # User 2 cannot access admin's trips/masters, gets clean general starter (NOT admin's private 43 items),
        # and does not receive private classic_* keys from /api/presets/translations
        assert client.get(f"/api/trips/{trip_id}").status_code == 404
        assert client.get(f"/api/master-lists/{ski_master_id}").status_code == 404

        user2_masters = client.get("/api/master-lists").json()
        assert len(user2_masters) == 1
        assert user2_masters[0]["activity_tag"] == "general_vacation"
        assert user2_masters[0]["item_count"] != 43

        user2_translations = client.get("/api/presets/translations").json()
        assert not any(k.startswith("classic_") for k in user2_translations)


def test_family_packing_partial_qty_and_next_time_note():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200

        # 1. Save household family profile in preferences
        family = [
            {"name": "Mom", "color": "#B8522E"},
            {"name": "Dad", "color": "#2563EB"},
            {"name": "Maya", "color": "#2F5D46"},
        ]
        pref_res = client.patch(
            "/api/users/me/preferences",
            json={"family_members": family, "current_view": "person"},
        )
        assert pref_res.status_code == 200
        assert len(pref_res.json()["preferences"]["family_members"]) == 3

        # 2. New trip inherits household family profile automatically
        masters = client.get("/api/master-lists").json()
        master_id = masters[0]["id"]
        trip_res = client.post(
            "/api/trips",
            json={"title": "Family Beach Weekend", "source_master_list_id": master_id},
        )
        assert trip_res.status_code == 201
        trip = trip_res.json()
        trip_id = trip["id"]
        assert [t["name"] for t in trip["travelers"]] == ["Mom", "Dad", "Maya"]

        # 3. Create family item with traveler, qty_required=5, bag_type=morning_of, is_essential=True
        item_res = client.post(
            f"/api/trips/{trip_id}/items",
            json={
                "text": "Kids Underwear",
                "category": "clothing",
                "traveler": "Maya",
                "qty_required": 5,
                "bag_type": "morning_of",
                "is_essential": True,
            },
        )
        assert item_res.status_code == 201
        item = item_res.json()
        item_id = item["id"]
        assert item["traveler"] == "Maya"
        assert item["qty_required"] == 5
        assert item["qty_packed"] == 0
        assert item["bag_type"] == "morning_of"
        assert item["is_essential"] is True
        assert item["status"] == "pending"

        # 4. Partial packing (3 / 5) stays pending; hitting 5 / 5 auto-promotes to packed; stepping to 4 / 5 demotes to pending
        p3 = client.patch(f"/api/items/{item_id}", json={"qty_packed": 3}).json()
        assert p3["qty_packed"] == 3 and p3["status"] == "pending"

        p5 = client.patch(f"/api/items/{item_id}", json={"qty_packed": 5}).json()
        assert p5["qty_packed"] == 5 and p5["status"] == "packed"

        p4 = client.patch(f"/api/items/{item_id}", json={"qty_packed": 4}).json()
        assert p4["qty_packed"] == 4 and p4["status"] == "pending"

        # 4.5 Essential items cannot be skipped until unstarred
        skip_blocked = client.patch(f"/api/items/{item_id}", json={"status": "skipped"})
        assert skip_blocked.status_code == 400
        unstar_and_skip = client.patch(f"/api/items/{item_id}", json={"is_essential": False, "status": "skipped"})
        assert unstar_and_skip.status_code == 200 and unstar_and_skip.json()["status"] == "skipped"
        # Re-starring restores from skipped -> pending automatically
        restar = client.patch(f"/api/items/{item_id}", json={"is_essential": True})
        assert restar.status_code == 200 and restar.json()["status"] == "pending"

        # 5. Save Quick "Next time..." note and sync to linked Master List
        note_res = client.patch(
            f"/api/trips/{trip_id}",
            json={
                "next_time_note": "Bring extra wipes and fewer jackets",
                "sync_next_time_to_master": True,
            },
        )
        assert note_res.status_code == 200
        assert note_res.json()["next_time_note"] == "Bring extra wipes and fewer jackets"
        assert note_res.json()["source_master_next_time_note"] == "Bring extra wipes and fewer jackets"

        ml = client.get(f"/api/master-lists/{master_id}").json()
        assert ml["next_time_note"] == "Bring extra wipes and fewer jackets"


def test_scoped_no_login_guest_share_links():
    with TestClient(app) as client:
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200

        trip = client.post("/api/trips", json={"title": "Family Ski Trip", "seed_defaults": False}).json()
        trip_id = trip["id"]

        # Create 2 items: one for Dad (flagged To Buy), one for Mom
        dad_item = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Ski Gloves", "category": "clothing", "traveler": "Dad", "qty_required": 2, "errand_tag": "to_buy"},
        ).json()
        dad_shop = client.post(
            f"/api/trips/{trip_id}/shopping-items",
            json={"trip_item_id": dad_item["id"], "title": "Ski Gloves", "category": "clothing"},
        ).json()
        assert dad_shop["status"] == "to_buy"
        mom_item = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Passport", "category": "flight", "traveler": "Mom"},
        ).json()

        # Owner creates a share link scoped strictly to Dad
        link_res = client.post(
            f"/api/trips/{trip_id}/share-links",
            json={"scope_type": "checklist", "traveler_filter": "Dad", "label": "Dad — Family Ski Trip", "lang": "en"},
        )
        assert link_res.status_code == 201
        token = link_res.json()["token"]
        assert link_res.json()["url_path"] == f"/s/{token}"

        # Re-creating for the exact same scope reuses the token cleanly
        reuse_res = client.post(
            f"/api/trips/{trip_id}/share-links",
            json={"scope_type": "checklist", "traveler_filter": "Dad", "label": "Dad — Family Ski Trip", "lang": "en"},
        )
        assert reuse_res.json()["token"] == token

        # Use a completely unauthenticated guest client (no login cookie!)
        with TestClient(app) as guest:
            page = guest.get(f"/s/{token}")
            assert page.status_code == 200
            assert "noindex" in page.headers.get("x-robots-tag", "")

            data = guest.get(f"/api/shared/{token}")
            assert data.status_code == 200
            payload = data.json()
            assert payload["trip_title"] == "Family Ski Trip"
            assert len(payload["items"]) == 1
            assert payload["items"][0]["id"] == dad_item["id"]
            assert len(payload["shopping_items"]) == 1
            assert payload["shopping_items"][0]["trip_item_id"] == dad_item["id"]
            assert payload["shopping_items"][0]["status"] == "to_buy"

            # Guest can adjust qty_packed, qty_required, and note on Dad's item live
            p1 = guest.patch(f"/api/shared/{token}/items/{dad_item['id']}", json={"qty_packed": 1, "note": "Packed 1 pair"})
            assert p1.status_code == 200
            assert p1.json()["qty_packed"] == 1 and p1.json()["status"] == "pending" and p1.json()["note"] == "Packed 1 pair"

            p2 = guest.patch(f"/api/shared/{token}/items/{dad_item['id']}", json={"qty_packed": 2})
            assert p2.status_code == 200
            assert p2.json()["qty_packed"] == 2 and p2.json()["status"] == "packed"

            # Guest CANNOT touch Mom's item outside the shared scope!
            forbidden = guest.patch(f"/api/shared/{token}/items/{mom_item['id']}", json={"status": "packed"})
            assert forbidden.status_code == 404

        # Owner verifies Dad's live updates appear in the main trip AND linked To Buy item synced to bought!
        refreshed = client.get(f"/api/trips/{trip_id}").json()
        ref_dad = next(i for i in refreshed["items"] if i["id"] == dad_item["id"])
        assert ref_dad["status"] == "packed" and ref_dad["qty_packed"] == 2 and ref_dad["note"] == "Packed 1 pair"
        ref_shop = next(s for s in refreshed["shopping_items"] if s["trip_item_id"] == dad_item["id"])
        assert ref_shop["status"] == "bought"

        # Owner revokes all share links -> guest immediately receives 404
        rev = client.delete(f"/api/trips/{trip_id}/share-links")
        assert rev.status_code == 200 and rev.json()["revoked"] == 1
        with TestClient(app) as guest:
            assert guest.get(f"/api/shared/{token}").status_code == 404

        # Verify preset-backed trip (items with preset_key) serializes translations cleanly without 500
        seeded_trip = client.post("/api/trips", json={"title": "Seeded Preset Trip", "seed_defaults": True}).json()
        seeded_link = client.post(
            f"/api/trips/{seeded_trip['id']}/share-links",
            json={"scope_type": "checklist", "label": "Seeded Preset Trip", "lang": "he"},
        ).json()
        with TestClient(app) as guest:
            s_res = guest.get(f"/api/shared/{seeded_link['token']}")
            assert s_res.status_code == 200
            assert len(s_res.json()["preset_translations"]) > 0
            # Verify /s/{token} HTML serves generic privacy-masked DonePacking OG tags without leaking trip title
            html_res = guest.get(f"/s/{seeded_link['token']}")
            assert html_res.status_code == 200
            assert 'og:site_name" content="DonePacking"' in html_res.text
            assert 'og:title" content="DonePacking — Shared Packing List"' in html_res.text
            assert "/icons/icon-512.png" in html_res.text
            assert "Seeded Preset Trip" not in html_res.text


def test_custom_categories_workflow():
    with TestClient(app) as client:
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200

        # Save custom category in user preferences
        pref = client.patch(
            "/api/users/me/preferences",
            json={"custom_categories": [{"id": "cat_baby", "name": "Baby & Toddler", "icon": "fa-baby-carriage"}]},
        )
        assert pref.status_code == 200
        assert pref.json()["preferences"]["custom_categories"][0]["id"] == "cat_baby"

        # Create trip item with custom category slug
        trip = client.post("/api/trips", json={"title": "Baby Trip", "seed_defaults": False}).json()
        item_res = client.post(
            f"/api/trips/{trip['id']}/items",
            json={"text": "Diapers", "category": "cat_baby", "qty_required": 20},
        )
        assert item_res.status_code == 201
        assert item_res.json()["category"] == "cat_baby"

        # Stats includes custom category bucket
        stats = client.get("/api/stats").json()
        assert any(b["category"] == "cat_baby" and b["total"] == 1 for b in stats["category_breakdown"])

        # Shared guest link returns owner's custom_categories for clean rendering
        link = client.post(
            f"/api/trips/{trip['id']}/share-links",
            json={"scope_type": "checklist", "label": "Baby Trip", "lang": "en"},
        ).json()
        with TestClient(app) as guest:
            shared = guest.get(f"/api/shared/{link['token']}").json()
            assert any(c["id"] == "cat_baby" and c["name"] == "Baby & Toddler" for c in shared["custom_categories"])


def test_preset_library_and_bulk_add_items():
    with TestClient(app) as client:
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200

        # Pre-defined library returns grouped lists without private classic_* keys
        lib = client.get("/api/presets/library?lang=en")
        assert lib.status_code == 200
        groups = lib.json()["groups"]
        group_ids = [g["id"] for g in groups]
        assert {"core", "kids", "ski", "beach"}.issubset(set(group_ids))
        for g in groups:
            assert all(not it["preset_key"].startswith("classic_") for it in g["items"])

        # Verify functional gear categories on specialized preset items (while keeping clothes/tech/docs in core buckets)
        ski_group = next(g for g in groups if g["id"] == "ski")
        beach_group = next(g for g in groups if g["id"] == "beach")
        kids_group = next(g for g in groups if g["id"] == "kids")
        ski_by_key = {it["preset_key"]: it["category"] for it in ski_group["items"]}
        beach_by_key = {it["preset_key"]: it["category"] for it in beach_group["items"]}
        kids_by_key = {it["preset_key"]: it["category"] for it in kids_group["items"]}
        assert ski_by_key["ski_goggles"] == "ski_gear" and ski_by_key["ski_helmet"] == "ski_gear"
        assert ski_by_key["ski_jacket"] == "clothing" and ski_by_key["ski_action_cam"] == "electronics"
        assert beach_by_key["beach_snorkel"] == "beach_gear" and beach_by_key["beach_swimwear"] == "clothing"
        assert kids_by_key["demo_kids_wipes"] == "baby_gear" and kids_by_key["demo_kids_docs"] == "flight"

        # Bulk-add 2 ski items into a custom category, then re-send 1 duplicate -> duplicate auto-skipped
        pick = ski_group["items"][:2]
        trip = client.post("/api/trips", json={"title": "Winter Trip", "seed_defaults": False}).json()
        bulk1 = client.post(
            f"/api/trips/{trip['id']}/items/bulk",
            json={
                "items": [
                    {"text": pick[0]["text"], "preset_key": pick[0]["preset_key"], "category": "cat_ski"},
                    {"text": pick[1]["text"], "preset_key": pick[1]["preset_key"], "category": "cat_ski"},
                ]
            },
        )
        assert bulk1.status_code == 201
        assert len(bulk1.json()) == 2
        assert all(i["category"] == "cat_ski" and i["preset_key"] for i in bulk1.json())

        # Default store routing for new functional gear categories
        shop_ski = client.post(
            f"/api/trips/{trip['id']}/shopping-items",
            json={"title": "Ski Goggles", "category": "ski_gear"},
        )
        assert shop_ski.status_code == 201 and shop_ski.json()["store"] == "Outdoor & Gear"
        shop_baby = client.post(
            f"/api/trips/{trip['id']}/shopping-items",
            json={"title": "Wet Wipes", "category": "baby_gear"},
        )
        assert shop_baby.status_code == 201 and shop_baby.json()["store"] == "Baby & Kids"

        bulk_dup = client.post(
            f"/api/trips/{trip['id']}/items/bulk",
            json={"items": [{"text": pick[0]["text"], "preset_key": pick[0]["preset_key"], "category": "cat_ski"}]},
        )
        assert bulk_dup.status_code == 201
        assert len(bulk_dup.json()) == 0

        # Verify French & Spanish preset catalog, library, and user language preferences
        for lang_code, expected_core_name in [("fr", "Essentiels de base"), ("es", "Básicos imprescindibles")]:
            cat_res = client.get(f"/api/presets/catalog?lang={lang_code}")
            assert cat_res.status_code == 200
            lib_res = client.get(f"/api/presets/library?lang={lang_code}")
            assert lib_res.status_code == 200
            core_grp = next(g for g in lib_res.json()["groups"] if g["id"] == "core")
            assert core_grp["name"] == expected_core_name
            assert all(it["text"] for it in core_grp["items"])
            pref_res = client.patch("/api/users/me/preferences", json={"language": lang_code})
            assert pref_res.status_code == 200 and pref_res.json()["preferences"]["language"] == lang_code


def test_public_self_registration_localized_workspace(monkeypatch):
    from app.config import get_settings
    from app.main import _REGISTER_RATE_BUCKETS

    _REGISTER_RATE_BUCKETS.clear()
    monkeypatch.setenv("ALLOW_PUBLIC_SIGNUP", "true")
    get_settings.cache_clear()
    try:
        with TestClient(app) as client:
            me = client.get("/api/auth/me").json()
            assert me["allow_public_signup"] is True

            reg = client.post(
                "/api/auth/register",
                json={
                    "email": "sofia@donepacking.app",
                    "password": "StrongPassword123!",
                    "display_name": "Sofía",
                    "lang": "es",
                    "dark_mode": True,
                },
            )
            assert reg.status_code == 201
            u = reg.json()
            assert u["display_name"] == "Sofía"
            assert u["role"] == "user"
            assert u["preferences"]["language"] == "es"
            assert u["preferences"]["dark_mode"] is True

            # Starter trip and master list are seeded in Spanish, not Hebrew
            trips = client.get("/api/trips").json()
            assert len(trips) == 1 and trips[0]["title"] == "Mis próximas vacaciones"
            masters = client.get("/api/master-lists").json()
            assert len(masters) == 1 and masters[0]["title"] == "Lista base de vacaciones"

            # Duplicate email rejected with 409
            dup = client.post(
                "/api/auth/register",
                json={
                    "email": "sofia@donepacking.app",
                    "password": "StrongPassword123!",
                    "display_name": "Sofía 2",
                    "lang": "es",
                },
            )
            assert dup.status_code == 409
    finally:
        monkeypatch.setenv("ALLOW_PUBLIC_SIGNUP", "false")
        get_settings.cache_clear()


def test_optional_named_bags_lifecycle():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200
        trips = client.get("/api/trips").json()
        trip_id = trips[0]["id"]
        assert trips[0]["bags"] == []

        # 1. Add optional named bags to the trip
        bags_payload = [
            {"id": "bag_maya", "name": "Maya's suitcase", "type": "checked"},
            {"id": "bag_dad", "name": "Dad's backpack", "type": "carry_on"},
        ]
        upd = client.patch(f"/api/trips/{trip_id}", json={"bags": bags_payload})
        assert upd.status_code == 200
        assert len(upd.json()["bags"]) == 2

        # 2. Assign an item to Maya's named suitcase and another to generic Car
        added = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Kids winter boots", "category": "clothing", "bag_type": "checked", "bag_id": "bag_maya"},
        )
        assert added.status_code == 201
        item_id = added.json()["id"]
        assert added.json()["bag_id"] == "bag_maya"
        assert added.json()["bag_type"] == "checked"

        car_item = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Booster seat", "category": "baby_gear", "bag_type": "car"},
        )
        assert car_item.status_code == 201
        assert car_item.json()["bag_type"] == "car"
        assert car_item.json()["bag_id"] is None

        # 3. Share link payload includes named bags
        share = client.post(f"/api/trips/{trip_id}/share-links", json={"scope_type": "checklist", "lang": "en"})
        assert share.status_code == 201
        pub = client.get(f"/api/shared/{share.json()['token']}")
        assert pub.status_code == 200
        assert any(b["id"] == "bag_maya" for b in pub.json()["bags"])

        # 4. Cloning trip preserves named bags and item bag_id
        cloned = client.post("/api/trips", json={"title": "Next Family Trip", "clone_from_trip_id": trip_id})
        assert cloned.status_code == 201
        assert len(cloned.json()["bags"]) == 2
        cloned_boots = next(i for i in cloned.json()["items"] if i["text"] == "Kids winter boots")
        assert cloned_boots["bag_id"] == "bag_maya"
        assert cloned_boots["bag_type"] == "checked"

        # 5. Deleting Maya's suitcase clears bag_id while preserving generic bag_type ('checked')
        del_bag = client.patch(f"/api/trips/{trip_id}", json={"bags": [bags_payload[1]]})
        assert del_bag.status_code == 200
        refreshed = client.get(f"/api/trips/{trip_id}").json()
        boots_after = next(i for i in refreshed["items"] if i["id"] == item_id)
        assert boots_after["bag_id"] is None
        assert boots_after["bag_type"] == "checked"


def test_scale_quantities_and_everyday_mini_templates():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200

        # 1. Verify all everyday mini-templates omit flight core items & translate across all 5 langs
        everyday_ids = [
            "sports_gym",
            "baby_toddler",
            "pool_day",
            "beach_day",
            "picnic_bbq",
            "sleepover",
            "summer_camp",
            "er_gobag",
            "pet_travel",
        ]
        for lang in ("he", "ru", "en", "fr", "es"):
            cat = client.get(f"/api/presets/catalog?lang={lang}").json()
            ev_mods = [a for a in cat["activities"] if a["group"] == "everyday"]
            assert [m["id"] for m in ev_mods] == everyday_ids
            assert all(m["include_core_by_default"] is False for m in ev_mods)
            trip_ids = {a["id"] for a in cat["activities"] if a["group"] != "everyday"}
            assert {"road_trip", "camping", "winter_city", "cruise"}.issubset(trip_ids)

        pool_preview = client.post("/api/presets/preview", json={"activity": "pool_day", "lang": "fr"}).json()
        pool_keys = {i["preset_key"] for i in pool_preview["items"]}
        assert "pool_swimsuits" in pool_keys
        assert "core_passport" not in pool_keys  # Everyday outing must NOT inject flight passports

        # 2. Verify bulk scale-quantities endpoint handles pending, packed (partial), and skipped cleanly
        trip = client.get("/api/trips").json()[0]
        trip_id = trip["id"]
        detail = client.get(f"/api/trips/{trip_id}").json()
        it_pending = detail["items"][0]
        it_packed = detail["items"][1]
        it_skipped = detail["items"][2]

        client.patch(f"/api/items/{it_packed['id']}", json={"status": "packed"})
        client.patch(f"/api/items/{it_skipped['id']}", json={"status": "skipped"})

        scaled = client.post(
            f"/api/trips/{trip_id}/scale-quantities",
            json={
                "items": [
                    {"item_id": it_pending["id"], "qty_required": 7},
                    {"item_id": it_packed["id"], "qty_required": 5},
                    {"item_id": it_skipped["id"], "qty_required": 9},
                ]
            },
        )
        assert scaled.status_code == 200
        by_id = {i["id"]: i for i in scaled.json()["items"]}
        assert by_id[it_pending["id"]]["qty_required"] == 7
        assert by_id[it_pending["id"]]["status"] == "pending"
        # Packed item scaled from 1 -> 5 preserves qty_packed=1 and transitions to partial pending
        assert by_id[it_packed["id"]]["qty_required"] == 5
        assert by_id[it_packed["id"]]["qty_packed"] == 1
        assert by_id[it_packed["id"]]["status"] == "pending"
        # Skipped item remains untouched
        assert by_id[it_skipped["id"]]["status"] == "skipped"
        assert by_id[it_skipped["id"]]["qty_required"] == 1


def test_dev_indexing_protection_and_absolute_og_tags():
    with TestClient(app) as client:
        # Non-prod environments send X-Robots-Tag and disallow crawling in /robots.txt
        robots = client.get("/robots.txt")
        assert robots.status_code == 200
        assert "Disallow: /" in robots.text
        assert robots.headers.get("x-robots-tag") == "noindex, nofollow"

        # Root HTML rewrites og:image + og:url to absolute HTTPS when behind TLS proxy and includes robots meta
        root = client.get("/", headers={"x-forwarded-proto": "https"})
        assert root.status_code == 200
        assert root.headers.get("x-robots-tag") == "noindex, nofollow"
        assert '<meta name="robots" content="noindex, nofollow" />' in root.text
        assert '<meta property="og:image" content="https://testserver/icons/icon-512.png" />' in root.text
        assert '<meta property="og:url" content="https://testserver/" />' in root.text


def test_food_drinks_category_and_remove_skipped_items():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200

        # 1. Preset food/snack items use built-in food_drinks category
        pool = client.post("/api/presets/preview", json={"activity": "pool_day", "lang": "en"}).json()
        snack = next(i for i in pool["items"] if i["preset_key"] == "pool_snacks_water")
        assert snack["category"] == "food_drinks"

        # 2. Clone a trip from Master List, add a food_drinks item, verify Supermarket auto-mapping
        masters = client.get("/api/master-lists").json()
        ml_id = masters[0]["id"]
        ml_before = client.get(f"/api/master-lists/{ml_id}").json()
        ml_count_before = len(ml_before["items"])

        trip = client.post(
            f"/api/master-lists/{ml_id}/create-trip",
            json={"title": "Road Trip Cleanup Test"},
        ).json()
        trip_id = trip["id"]

        food_it = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Apples & trail mix", "category": "food_drinks"},
        )
        assert food_it.status_code == 201
        assert food_it.json()["category"] == "food_drinks"
        shop_res = client.post(
            f"/api/trips/{trip_id}/shopping-items",
            json={"trip_item_id": food_it.json()["id"]},
        )
        assert shop_res.status_code == 201
        assert shop_res.json()["store"] == "Supermarket"

        # 3. Mark two items as skipped, one as packed, then remove_skipped
        trip_items = client.get(f"/api/trips/{trip_id}").json()["items"]
        skip_a = trip_items[0]["id"]
        skip_b = trip_items[1]["id"]
        keep_packed = trip_items[2]["id"]
        keep_pending = trip_items[3]["id"]
        initial_total = len(trip_items)

        assert client.patch(f"/api/items/{skip_a}", json={"status": "skipped"}).status_code == 200
        assert client.patch(f"/api/items/{skip_b}", json={"status": "skipped"}).status_code == 200
        assert client.patch(f"/api/items/{keep_packed}", json={"status": "packed"}).status_code == 200

        cleaned = client.post(f"/api/trips/{trip_id}/reset", json={"mode": "remove_skipped"})
        assert cleaned.status_code == 200
        remaining_items = cleaned.json()["items"]
        remaining_ids = {i["id"] for i in remaining_items}
        assert len(remaining_items) == initial_total - 2
        assert skip_a not in remaining_ids
        assert skip_b not in remaining_ids
        assert keep_packed in remaining_ids
        assert keep_pending in remaining_ids
        assert all(i["status"] != "skipped" for i in remaining_items)

        # 4. Master List must remain 100% untouched
        ml_after = client.get(f"/api/master-lists/{ml_id}").json()
        assert len(ml_after["items"]) == ml_count_before

        # 5. Sports & Gym preset uses dedicated sports_gear category & library exposes trip/everyday groups
        gym = client.post("/api/presets/preview", json={"activity": "sports_gym", "lang": "fr"}).json()
        gym_shoes = next(i for i in gym["items"] if i["preset_key"] == "gym_shoes")
        assert gym_shoes["category"] == "sports_gear"
        assert "Baskets" in gym_shoes["text"]
        lib = client.get("/api/presets/library?lang=en").json()["groups"]
        by_gid = {g["id"]: g for g in lib}
        assert by_gid["road_trip"]["group"] == "trip"
        assert by_gid["sports_gym"]["group"] == "everyday"
        assert by_gid["pet_travel"]["group"] == "everyday"
        gym_it = client.post(
            f"/api/trips/{trip_id}/items",
            json={"text": "Running shoes", "category": "sports_gear"},
        ).json()
        gym_shop = client.post(
            f"/api/trips/{trip_id}/shopping-items",
            json={"trip_item_id": gym_it["id"]},
        ).json()
        assert gym_shop["store"] == "Outdoor & Gear"


def test_login_rate_limit_and_reset():
    with TestClient(app) as client:
        for _ in range(8):
            res = client.post(
                "/api/auth/login",
                json={"email": "admin@donepacking.app", "password": "WrongPassword999!"},
            )
            assert res.status_code == 401

        # 9th attempt for same email is blocked with 429
        blocked = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert blocked.status_code == 429

        # Clearing buckets allows login and resets email bucket
        _LOGIN_RATE_BUCKETS.clear()
        ok = client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        )
        assert ok.status_code == 200


def test_session_revocation_change_password_and_logout_all():
    with TestClient(app) as client_a, TestClient(app) as client_b:
        # Admin creates a regular user so we don't mutate the admin password
        assert client_a.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200
        created = client_a.post(
            "/api/internal/ops-secret99x/users",
            json={
                "email": "revoker@donepacking.app",
                "password": "OldPassword123!",
                "display_name": "Revoker",
                "role": "user",
            },
        )
        assert created.status_code == 201
        client_a.post("/api/auth/logout")

        # Both devices sign in as revoker@donepacking.app
        assert client_a.post(
            "/api/auth/login",
            json={"email": "revoker@donepacking.app", "password": "OldPassword123!"},
        ).status_code == 200
        assert client_b.post(
            "/api/auth/login",
            json={"email": "revoker@donepacking.app", "password": "OldPassword123!"},
        ).status_code == 200
        assert client_a.get("/api/trips").status_code == 200
        assert client_b.get("/api/trips").status_code == 200

        # Device A changes password -> Device A stays signed in with fresh token_version, Device B is revoked!
        chg = client_a.post(
            "/api/auth/change-password",
            json={"current_password": "OldPassword123!", "new_password": "NewPassword456!"},
        )
        assert chg.status_code == 200
        assert client_a.get("/api/trips").status_code == 200
        assert client_b.get("/api/trips").status_code == 401

        # Device A calls logout-all -> Device A's cookie is cleared AND saved old cookie token is rejected
        from app.config import get_settings
        cookie_name = get_settings().cookie_name
        old_token = client_a.cookies.get(cookie_name)
        assert old_token
        assert client_a.post("/api/auth/logout-all").status_code == 200
        assert client_a.get("/api/trips").status_code == 401
        client_a.cookies.set(cookie_name, old_token)
        assert client_a.get("/api/trips").status_code == 401


def test_skip_nudge_survives_remove_skipped_and_trip_delete():
    with TestClient(app) as client:
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200

        # Trip 1: skip "Heavy ski boots", then remove_skipped
        t1 = client.post("/api/trips", json={"title": "Trip One", "seed_defaults": False}).json()
        it1 = client.post(
            f"/api/trips/{t1['id']}/items",
            json={"text": "Heavy ski boots", "category": "ski_gear"},
        ).json()
        assert client.patch(f"/api/items/{it1['id']}", json={"status": "skipped"}).status_code == 200
        assert client.post(f"/api/trips/{t1['id']}/reset", json={"mode": "remove_skipped"}).status_code == 200

        # Trip 2: skip "Heavy ski boots", then delete the whole trip
        t2 = client.post("/api/trips", json={"title": "Trip Two", "seed_defaults": False}).json()
        it2 = client.post(
            f"/api/trips/{t2['id']}/items",
            json={"text": "Heavy ski boots", "category": "ski_gear"},
        ).json()
        assert client.patch(f"/api/items/{it2['id']}", json={"status": "skipped"}).status_code == 200

        # Also test an item that is skipped then restored -> must NOT count as skipped
        it_restored = client.post(
            f"/api/trips/{t2['id']}/items",
            json={"text": "Restored jacket", "category": "clothing"},
        ).json()
        assert client.patch(f"/api/items/{it_restored['id']}", json={"status": "skipped"}).status_code == 200
        assert client.patch(f"/api/items/{it_restored['id']}", json={"status": "pending"}).status_code == 200

        assert client.delete(f"/api/trips/{t2['id']}").status_code == 204

        stats = client.get("/api/stats").json()
        skipped_map = {s["text"]: s["skip_count"] for s in stats["top_skipped_items"]}
        assert skipped_map.get("Heavy ski boots", 0) == 2
        assert "Restored jacket" not in skipped_map


def test_health_gating_in_prod_and_startup_secret_guard(monkeypatch):
    import asyncio
    from app.config import Settings
    import app.main as main_mod

    prod_settings = Settings(
        app_env="prod",
        database_url="sqlite:///./test_donepacking.db",
        jwt_secret="prod-super-strong-secret-key-at-least-32-chars",
        admin_email="admin@donepacking.app",
        admin_password="ProdStrongPassword123!",
        admin_portal_slug="ops-secret99x",
    )

    with TestClient(app) as client:
        monkeypatch.setattr(main_mod, "get_settings", lambda: prod_settings)
        # Unauthenticated health hides db_engine and app_env in prod
        pub_h = client.get("/api/health").json()
        assert pub_h["status"] == "ok"
        assert pub_h["db_connected"] is True
        assert "db_engine" not in pub_h
        assert "app_env" not in pub_h

        # Authenticated admin sees db_engine and app_env
        monkeypatch.undo()
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200
        monkeypatch.setattr(main_mod, "get_settings", lambda: prod_settings)
        # Need same jwt_secret for cookie check: use the active secret
        prod_same_jwt = prod_settings.model_copy(
            update={"jwt_secret": "test-secret-key-at-least-32-characters-long"}
        )
        monkeypatch.setattr(main_mod, "get_settings", lambda: prod_same_jwt)
        adm_h = client.get("/api/health").json()
        assert adm_h["db_engine"] in ("SQLite (Local)", "PostgreSQL")
        assert adm_h["app_env"] == "prod"

    # Startup secret guard refuses insecure defaults in non-local app_env
    weak_jwt = prod_settings.model_copy(update={"jwt_secret": "dev-only-change-me-in-production-32chars"})
    monkeypatch.setattr(main_mod, "get_settings", lambda: weak_jwt)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        asyncio.run(main_mod.lifespan(app).__aenter__())

    weak_pwd = prod_settings.model_copy(update={"admin_password": "ChangeMe123!"})
    monkeypatch.setattr(main_mod, "get_settings", lambda: weak_pwd)
    with pytest.raises(RuntimeError, match="ADMIN_PASSWORD"):
        asyncio.run(main_mod.lifespan(app).__aenter__())


def test_user_data_export_and_self_delete_account():
    with TestClient(app) as client:
        # Log in as sole active admin -> self-delete must be blocked
        assert client.post(
            "/api/auth/login",
            json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
        ).status_code == 200
        sole_del = client.request(
            "DELETE",
            "/api/users/me",
            json={"current_password": "TestAdminPass123!"},
        )
        assert sole_del.status_code == 400
        assert "administrator" in sole_del.json()["detail"].lower()

        # Create a regular user and switch to them
        assert client.post(
            "/api/internal/ops-secret99x/users",
            json={
                "email": "privacy@donepacking.app",
                "password": "PrivacyUser123!",
                "display_name": "Privacy User",
                "role": "user",
            },
        ).status_code == 201
        client.post("/api/auth/logout")

        assert client.post(
            "/api/auth/login",
            json={"email": "privacy@donepacking.app", "password": "PrivacyUser123!"},
        ).status_code == 200

        trip = client.post("/api/trips", json={"title": "Athens Family", "seed_defaults": False}).json()
        item = client.post(
            f"/api/trips/{trip['id']}/items",
            json={"text": "Sunscreen SPF50", "category": "toiletries"},
        ).json()
        assert client.post(
            f"/api/trips/{trip['id']}/shopping-items",
            json={"trip_item_id": item["id"]},
        ).status_code == 201
        share = client.post(
            f"/api/trips/{trip['id']}/share-links",
            json={"scope_type": "checklist", "label": "Dad"},
        ).json()
        assert share["token"]

        # Export JSON contains full portable user data
        exp = client.get("/api/users/me/export")
        assert exp.status_code == 200
        assert "attachment" in exp.headers.get("content-disposition", "")
        data = exp.json()
        assert data["user"]["email"] == "privacy@donepacking.app"
        assert any(tr["title"] == "Athens Family" for tr in data["trips"])
        athens = next(tr for tr in data["trips"] if tr["title"] == "Athens Family")
        assert any(it["text"] == "Sunscreen SPF50" for it in athens["items"])
        assert len(athens["shopping_items"]) == 1

        # Wrong password rejected
        bad_del = client.request(
            "DELETE",
            "/api/users/me",
            json={"current_password": "WrongPassword!"},
        )
        assert bad_del.status_code == 400

        # Correct password deletes account, clears session, revokes share links, and prevents login
        ok_del = client.request(
            "DELETE",
            "/api/users/me",
            json={"current_password": "PrivacyUser123!"},
        )
        assert ok_del.status_code == 200
        assert client.get("/api/trips").status_code == 401
        assert client.get(f"/api/shared/{share['token']}").status_code == 404
        assert client.post(
            "/api/auth/login",
            json={"email": "privacy@donepacking.app", "password": "PrivacyUser123!"},
        ).status_code == 401


def test_private_wardrobe_and_daily_outfit_planner_workflow(tmp_path, monkeypatch):
    """End-to-end verification of My Closet + Day-by-Day Outfit Planner + Deduplicated Packing Sync."""
    from datetime import timedelta
    import uuid
    from app.config import get_settings
    from app.database import SessionLocal
    from app.models import WardrobeItem, utcnow

    monkeypatch.setenv("WARDROBE_STORAGE_BACKEND", "local")
    monkeypatch.setenv("WARDROBE_LOCAL_DIR", str(tmp_path / "wardrobe_store"))
    get_settings.cache_clear()

    # Valid minimal RIFF/WEBP payload (28 bytes)
    valid_webp = b"RIFF\x14\x00\x00\x00WEBPVP8 \x08\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
    fake_payload = b"NOT_AN_IMAGE_PAYLOAD_1234567890"

    try:
        with TestClient(app) as admin_client, TestClient(app) as other_client:
            # 1. Login as admin and create a second user to verify strict cross-user isolation
            assert admin_client.post(
                "/api/auth/login",
                json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
            ).status_code == 200
            assert admin_client.post(
                "/api/internal/ops-secret99x/users",
                json={
                    "email": "closet-other@donepacking.app",
                    "password": "OtherUser123!",
                    "display_name": "Other Closet User",
                    "role": "user",
                },
            ).status_code == 201
            assert other_client.post(
                "/api/auth/login",
                json={"email": "closet-other@donepacking.app", "password": "OtherUser123!"},
            ).status_code == 200

            # 2. Request presigned upload URLs (same 3-step contract as R2/S3)
            up_req = admin_client.post(
                "/api/wardrobe/upload-url",
                json={"content_type": "image/webp", "main_size": len(valid_webp), "thumb_size": len(valid_webp)},
            )
            assert up_req.status_code == 200
            up_info = up_req.json()
            assert up_info["image_key"].endswith("_full.webp")
            assert up_info["thumb_key"].endswith("_thumb.webp")

            # Reject spoofed magic bytes with 400
            bad_put = admin_client.put(
                up_info["image_upload_url"],
                content=fake_payload,
                headers={"Content-Type": "image/webp"},
            )
            assert bad_put.status_code == 400

            # Cross-user upload token reuse must be forbidden (403)
            cross_put = other_client.put(
                up_info["image_upload_url"],
                content=valid_webp,
                headers={"Content-Type": "image/webp"},
            )
            assert cross_put.status_code == 403

            # Owner uploads valid compressed main + thumb WebP blobs
            assert admin_client.put(
                up_info["image_upload_url"], content=valid_webp, headers={"Content-Type": "image/webp"}
            ).status_code == 200
            assert admin_client.put(
                up_info["thumb_upload_url"], content=valid_webp, headers={"Content-Type": "image/webp"}
            ).status_code == 200

            # 3. Create garments in My Closet (1 with photo, 2 text-only)
            skirt = admin_client.post(
                "/api/wardrobe/items",
                json={
                    "id": up_info["item_id"],
                    "name": "Black Satin Skirt",
                    "category": "bottom",
                    "tags": ["Evening", "Black", "evening"],
                    "image_key": up_info["image_key"],
                    "thumb_key": up_info["thumb_key"],
                },
            )
            assert skirt.status_code == 201
            skirt_data = skirt.json()
            assert skirt_data["tags"] == ["evening", "black"]
            assert skirt_data["thumb_url"] == f"/api/wardrobe/media/{skirt_data['id']}/thumb"

            heels = admin_client.post(
                "/api/wardrobe/items",
                json={"name": "Strappy Black Heels", "category": "shoes", "tags": ["evening"]},
            ).json()
            old_sweater = admin_client.post(
                "/api/wardrobe/items",
                json={"name": "Old Winter Sweater", "category": "top", "tags": ["winter"]},
            ).json()

            # 4. Private media ownership isolation: owner gets 200 WebP, other user gets 404, unauth gets 401
            media_ok = admin_client.get(skirt_data["thumb_url"])
            assert media_ok.status_code == 200
            assert media_ok.headers["content-type"].startswith("image/webp")
            assert other_client.get(skirt_data["thumb_url"]).status_code == 404
            with TestClient(app) as anon:
                assert anon.get(skirt_data["thumb_url"]).status_code == 401

            # 5. Create a trip and assign the SAME Black Satin Skirt to TWO outfits (Day 1 Dinner & Day 3 Morning)
            trip = admin_client.post(
                "/api/trips",
                json={"title": "Rome Long Weekend", "seed_defaults": False, "start_date": "2026-10-14", "end_date": "2026-10-17"},
            ).json()
            trip_id = trip["id"]

            outfit1 = admin_client.post(
                f"/api/trips/{trip_id}/outfits",
                json={
                    "day_index": 1,
                    "occasion": "Dinner",
                    "notes": "Trattoria reservation",
                    "wardrobe_item_ids": [skirt_data["id"], heels["id"]],
                },
            )
            assert outfit1.status_code == 201
            outfit1_id = outfit1.json()["id"]
            assert len(outfit1.json()["items"]) == 2

            outfit2 = admin_client.post(
                f"/api/trips/{trip_id}/outfits",
                json={
                    "day_index": 3,
                    "occasion": "Morning",
                    "wardrobe_item_ids": [skirt_data["id"]],
                },
            )
            assert outfit2.status_code == 201
            outfit2_id = outfit2.json()["id"]

            # 6. Deduplication invariant: Black Satin Skirt appears EXACTLY ONCE in checklist_items with 2 outfit_refs!
            trip_detail = admin_client.get(f"/api/trips/{trip_id}").json()
            skirt_rows = [it for it in trip_detail["items"] if it["wardrobe_item_id"] == skirt_data["id"]]
            assert len(skirt_rows) == 1
            skirt_row = skirt_rows[0]
            assert skirt_row["text"] == "Black Satin Skirt"
            assert skirt_row["category"] == "clothing"
            assert skirt_row["wardrobe_thumb_url"] == f"/api/wardrobe/media/{skirt_data['id']}/thumb"
            assert len(skirt_row["outfit_refs"]) == 2
            assert {(r["day_index"], r["occasion"]) for r in skirt_row["outfit_refs"]} == {
                (1, "Dinner"),
                (3, "Morning"),
            }

            # 6b. Closet list exposes accurate cross-trip outfit_count per garment
            closet_now = admin_client.get("/api/wardrobe/items").json()["items"]
            closet_by_id = {w["id"]: w for w in closet_now}
            assert closet_by_id[skirt_data["id"]]["outfit_count"] == 2
            assert closet_by_id[heels["id"]]["outfit_count"] == 1
            assert closet_by_id[old_sweater["id"]]["outfit_count"] == 0

            # 7. Public /s/{token} share link must NEVER leak private wardrobe photo URLs
            share = admin_client.post(
                f"/api/trips/{trip_id}/share-links",
                json={"scope_type": "checklist", "label": "Partner"},
            ).json()
            with TestClient(app) as guest:
                shared_data = guest.get(f"/api/shared/{share['token']}").json()
                shared_skirt = next(i for i in shared_data["items"] if i["text"] == "Black Satin Skirt")
                assert shared_skirt.get("wardrobe_thumb_url") is None
                assert shared_skirt.get("wardrobe_image_url") is None

            # 8. Remove skirt from Outfit 1 -> still used in Outfit 2 (remaining_outfit_uses == 1), stays on packing list
            rem1 = admin_client.delete(f"/api/outfits/{outfit1_id}/items/{skirt_data['id']}")
            assert rem1.status_code == 200
            assert rem1.json()["remaining_outfit_uses"] == 1
            assert rem1.json()["auto_removed_from_packing"] is False

            # Remove heels from Outfit 1 (last outfit using heels) with remove_from_packing=true -> auto-removed
            rem_heels = admin_client.delete(
                f"/api/outfits/{outfit1_id}/items/{heels['id']}?remove_from_packing=true"
            )
            assert rem_heels.status_code == 200
            assert rem_heels.json()["remaining_outfit_uses"] == 0
            assert rem_heels.json()["auto_removed_from_packing"] is True

            # Verify heels removed from checklist while skirt remains with 1 outfit_ref
            after_rem = admin_client.get(f"/api/trips/{trip_id}").json()
            assert not any(i["wardrobe_item_id"] == heels["id"] for i in after_rem["items"])
            skirt_after_rem = next(i for i in after_rem["items"] if i["wardrobe_item_id"] == skirt_data["id"])
            assert len(skirt_after_rem["outfit_refs"]) == 1

            # 9. Direct Sprint-1 pack-from-wardrobe is also deduplicated
            pack_direct = admin_client.post(
                f"/api/trips/{trip_id}/pack-from-wardrobe",
                json={"wardrobe_item_ids": [skirt_data["id"], heels["id"]]},
            )
            assert pack_direct.status_code == 200
            assert pack_direct.json()["synced_count"] == 2
            after_direct = admin_client.get(f"/api/trips/{trip_id}").json()
            assert len([i for i in after_direct["items"] if i["wardrobe_item_id"] == skirt_data["id"]]) == 1
            assert len([i for i in after_direct["items"] if i["wardrobe_item_id"] == heels["id"]]) == 1

            # 10. Deleting Black Satin Skirt from Closet purges local image files AND preserves historical checklist row (SET NULL)
            stored_full = tmp_path / "wardrobe_store" / up_info["image_key"]
            stored_thumb = tmp_path / "wardrobe_store" / up_info["thumb_key"]
            assert stored_full.exists() and stored_thumb.exists()

            assert admin_client.delete(f"/api/wardrobe/items/{skirt_data['id']}").status_code == 204
            assert not stored_full.exists() and not stored_thumb.exists()

            after_del = admin_client.get(f"/api/trips/{trip_id}").json()
            preserved_row = next(i for i in after_del["items"] if i["text"] == "Black Satin Skirt")
            assert preserved_row["wardrobe_item_id"] is None
            assert preserved_row["wardrobe_thumb_url"] is None
            # Outfit 2 cascaded cleanly (no broken item reference)
            outfits_after = admin_client.get(f"/api/trips/{trip_id}/outfits").json()
            o2_after = next(o for o in outfits_after if o["id"] == outfit2_id)
            assert o2_after["items"] == []

            # 11. "Unused in 6+ months" filter + bulk delete
            with SessionLocal() as db:
                stale_row = db.get(WardrobeItem, uuid.UUID(old_sweater["id"]))
                assert stale_row is not None
                stale_row.created_at = utcnow() - timedelta(days=210)
                stale_row.last_used_at = None
                db.commit()

            stale_res = admin_client.get("/api/wardrobe/items?unused_months=6").json()
            stale_ids = {w["id"] for w in stale_res["items"]}
            assert old_sweater["id"] in stale_ids
            assert heels["id"] not in stale_ids  # heels was just packed, so last_used_at is fresh

            bulk_del = admin_client.post(
                "/api/wardrobe/items/bulk-delete",
                json={"ids": [old_sweater["id"], heels["id"]]},
            )
            assert bulk_del.status_code == 200
            assert bulk_del.json()["deleted"] == 2
            assert admin_client.get("/api/wardrobe/items").json()["total_count"] == 0

            # 12. Deleting a user's account purges their stored wardrobe photos from disk
            other_up = other_client.post(
                "/api/wardrobe/upload-url",
                json={"content_type": "image/webp", "main_size": len(valid_webp), "thumb_size": len(valid_webp)},
            ).json()
            assert other_client.put(
                other_up["image_upload_url"], content=valid_webp, headers={"Content-Type": "image/webp"}
            ).status_code == 200
            assert other_client.put(
                other_up["thumb_upload_url"], content=valid_webp, headers={"Content-Type": "image/webp"}
            ).status_code == 200
            assert other_client.post(
                "/api/wardrobe/items",
                json={
                    "id": other_up["item_id"],
                    "name": "Linen Shirt",
                    "category": "top",
                    "image_key": other_up["image_key"],
                    "thumb_key": other_up["thumb_key"],
                },
            ).status_code == 201
            other_file = tmp_path / "wardrobe_store" / other_up["image_key"]
            assert other_file.exists()

            assert other_client.request(
                "DELETE", "/api/users/me", json={"current_password": "OtherUser123!"}
            ).status_code == 200
            assert not other_file.exists()
    finally:
        monkeypatch.delenv("WARDROBE_LOCAL_DIR", raising=False)
        get_settings.cache_clear()


def test_ops_analytics_partner_export_and_access_control(tmp_path, monkeypatch):
    from app.config import get_settings
    from app.ops_routes import invalidate_ops_cache

    store_dir = tmp_path / "ops_wardrobe_store"
    store_dir.mkdir(parents=True, exist_ok=True)
    # Seed 1 deliberate orphaned file to prove orphan detection works accurately
    orphan_file = store_dir / "users" / "orphan-user" / "wardrobe" / "stale_full.webp"
    orphan_file.parent.mkdir(parents=True, exist_ok=True)
    orphan_file.write_bytes(b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 64)

    monkeypatch.setenv("WARDROBE_LOCAL_DIR", str(store_dir))
    get_settings.cache_clear()
    invalidate_ops_cache()
    try:
        with TestClient(app) as admin_client, TestClient(app) as user_client, TestClient(app) as guest_client:
            # 1. Guest -> 401 on /api/ops/analytics and 404 on cloaked internal route
            assert guest_client.get("/api/ops/analytics").status_code == 401
            assert guest_client.get("/api/ops/partner-export").status_code == 401
            assert guest_client.get("/api/internal/ops-secret99x/analytics").status_code == 404

            # 2. Admin provisions a real regular user -> regular user gets strict 403 on /api/ops/* and 404 on /api/internal/*
            assert admin_client.post(
                "/api/auth/login",
                json={"email": "admin@donepacking.app", "password": "TestAdminPass123!"},
            ).status_code == 200
            created_user = admin_client.post(
                "/api/internal/ops-secret99x/users",
                json={
                    "email": "real.family@donepacking.app",
                    "password": "RealUserPass123!",
                    "display_name": "Real Family",
                    "role": "user",
                },
            )
            assert created_user.status_code == 201
            real_user_id = created_user.json()["id"]

            assert user_client.post(
                "/api/auth/login",
                json={"email": "real.family@donepacking.app", "password": "RealUserPass123!"},
            ).status_code == 200
            assert user_client.patch(
                "/api/users/me/preferences",
                json={"language": "he", "dark_mode": True},
            ).status_code == 200
            assert user_client.get("/api/ops/analytics").status_code == 403
            assert user_client.get("/api/ops/partner-export").status_code == 403
            assert user_client.get("/api/internal/ops-secret99x/analytics").status_code == 404

            # 3. Real user creates 2 real trips (returning user!), 1 test trip, garments + deduplicated outfits, To Buy items, share link & events
            t1 = user_client.post(
                "/api/trips",
                json={
                    "title": "Greece Summer Family",
                    "destination": "Crete, Greece",
                    "start_date": "2027-07-10",
                    "end_date": "2027-07-15",
                    "seed_defaults": False,
                },
            ).json()
            t2 = user_client.post(
                "/api/trips",
                json={
                    "title": "Rome Long Weekend",
                    "destination": "  crete, greece  ",
                    "start_date": "2027-07-22",
                    "end_date": "2027-07-25",
                    "seed_defaults": False,
                },
            ).json()
            # A test trip that MUST be excluded when exclude_test=true
            user_client.post(
                "/api/trips",
                json={"title": "Test Sandbox Trip", "destination": "Test City", "seed_defaults": False},
            )

            user_client.patch(
                f"/api/trips/{t1['id']}",
                json={"travelers": [{"name": "Mom", "color": "#B8522E"}, {"name": "Dad", "color": "#2563EB"}]},
            )

            # Add private item note & garment -> MUST NEVER appear in partner export!
            user_client.post(
                f"/api/trips/{t1['id']}/items",
                json={"text": "Passport", "category": "flight", "note": "SUPER_SECRET_HOME_ALARM_CODE_9988"},
            )
            g1 = user_client.post("/api/wardrobe/items", json={"name": "Satin Skirt", "category": "bottom"}).json()
            g2 = user_client.post("/api/wardrobe/items", json={"name": "Tan Sandals", "category": "shoes"}).json()
            # Assign Sandals to 2 outfits + Skirt to 1 outfit -> 3 slots, 2 unique garments => 1 redundant item prevented!
            user_client.post(
                f"/api/trips/{t1['id']}/outfits",
                json={"day_index": 1, "occasion": "Morning", "wardrobe_item_ids": [g2["id"]]},
            )
            user_client.post(
                f"/api/trips/{t1['id']}/outfits",
                json={"day_index": 1, "occasion": "Dinner", "wardrobe_item_ids": [g1["id"], g2["id"]]},
            )

            # Add normalized To Buy duplicates across 2 trips ("Kids Sunscreen " vs "kids   sunscreen")
            s1 = user_client.post(
                f"/api/trips/{t1['id']}/shopping-items",
                json={"title": "Kids Sunscreen ", "store": "Pharmacy", "category": "toiletries"},
            ).json()
            user_client.patch(f"/api/shopping-items/{s1['id']}", json={"status": "bought"})
            user_client.post(
                f"/api/trips/{t2['id']}/shopping-items",
                json={"title": "kids   sunscreen", "store": "Pharmacy", "category": "toiletries"},
            )

            # Share link opened by guest -> logs share_link_opened server-side
            sh = user_client.post(
                f"/api/trips/{t1['id']}/share-links",
                json={"scope_type": "checklist", "label": "Partner"},
            ).json()
            assert guest_client.get(f"/api/shared/{sh['token']}").status_code == 200

            # Lightweight fire-and-forget ops events (both real user + admin to test excluded_events_count)
            assert user_client.post(
                "/api/events",
                json={"event_name": "app_visited", "session_id": "s1", "props": {"device": "mobile", "lang": "he", "theme": "dark"}},
            ).status_code == 202
            assert user_client.post(
                "/api/events",
                json={"event_name": "demo_played", "session_id": "s1", "props": {"lang": "he"}},
            ).status_code == 202
            assert user_client.post(
                "/api/events",
                json={"event_name": "demo_completed", "session_id": "s1", "props": {"lang": "he"}},
            ).status_code == 202
            assert admin_client.post(
                "/api/events",
                json={"event_name": "app_visited", "session_id": "admin-s1", "props": {"device": "desktop", "lang": "en", "theme": "light"}},
            ).status_code == 202
            assert user_client.post(
                "/api/events",
                json={"event_name": "invalid_event_name", "props": {}},
            ).status_code == 400

            # 4. Admin fetches analytics with exclude_test=true (excludes admin + Test Sandbox Trip!)
            an_res = admin_client.get("/api/ops/analytics?range=30d&exclude_test=true&force=true")
            assert an_res.status_code == 200
            an = an_res.json()
            assert an["meta"]["exclude_test"] is True
            assert an["meta"]["hidden_admin_test_users"] >= 1
            assert an["meta"]["hidden_admin_test_trips"] >= 1
            assert an["kpis"]["total_users"] == 1
            assert an["kpis"]["returning_users_count"] == 1
            assert an["kpis"]["returning_users_pct"] == 100.0
            assert an["kpis"]["shared_links_range"] == 1
            assert an["kpis"]["shared_link_unique_opens"] >= 1
            # When previous period was 0, delta must be "new" (never misleading +100%)
            assert an["kpis"]["trips_delta_pct"] == "new"
            assert an["kpis"]["new_users_delta_pct"] == "new"
            assert an["kpis"]["active_users_delta_pct"] == "new"
            # Deduplication value check
            cl = an["funnels"]["closet_outfits"]
            assert cl["total_outfit_garment_slots"] == 3
            assert cl["unique_packed_garments"] == 2
            assert cl["redundant_items_prevented"] == 1
            # Demo tour & device split tracked accurately
            assert an["funnels"]["demo_tour"]["played"] == 1
            assert an["funnels"]["demo_tour"]["completion_rate_pct"] == 100.0
            assert an["growth"]["device_breakdown"]["tracked"] is True
            assert an["growth"]["device_breakdown"]["mobile"] == 1
            # Normalized To Buy item merged across both trips (2 trips, 50% bought)
            top_tb = an["b2b"]["top_tobuy_items"]
            sun = next(r for r in top_tb if r["item_name"].lower() == "kids sunscreen")
            assert sun["trips_added"] == 2
            assert sun["pct_bought"] == 50.0
            # Normalized Destination merged ("Crete, Greece" + "  crete, greece  " = 2)
            dest = next(d for d in an["b2b"]["top_destinations"] if d["destination"].lower() == "crete, greece")
            assert dest["trip_count"] == 2
            # B2B instrumentation tracks excluded admin/test events transparently
            inst = an["b2b"]["instrumentation"]
            assert inst["total_events_all"] >= 5
            assert inst["excluded_events_count"] >= 1
            # Infra stats + exact orphan detection (1 seeded orphan file!) + persistence visibility
            assert an["infra"]["database"]["table_counts"]["ops_events"] >= 5
            assert an["infra"]["storage"]["orphan_count"] == 1
            assert isinstance(an["infra"]["storage"]["is_persistent_mount"], bool)

            # 5. Partner exports (JSON, CSV, Markdown) MUST contain ZERO PII even when exclude_test=false
            for excl in ("true", "false"):
                for fmt in ("json", "csv", "markdown"):
                    exp = admin_client.get(f"/api/ops/partner-export?range=30d&exclude_test={excl}&format={fmt}")
                    assert exp.status_code == 200
                    body_text = exp.text
                    assert "real.family@donepacking.app" not in body_text
                    assert "admin@donepacking.app" not in body_text
                    assert real_user_id not in body_text
                    assert "SUPER_SECRET_HOME_ALARM_CODE_9988" not in body_text
                    assert "/api/wardrobe/media/" not in body_text
                    assert "Kids Sunscreen" in body_text or "kids sunscreen" in body_text.lower()
    finally:
        monkeypatch.delenv("WARDROBE_LOCAL_DIR", raising=False)
        get_settings.cache_clear()
        invalidate_ops_cache()











