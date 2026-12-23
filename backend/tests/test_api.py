import os

os.environ["DATABASE_URL"] = "sqlite:///./test_packme.db"
os.environ["JWT_SECRET"] = "test-secret-key-at-least-32-characters-long"
os.environ["ADMIN_EMAIL"] = "admin@packme.dev"
os.environ["ADMIN_PASSWORD"] = "TestAdminPass123!"
os.environ["ADMIN_PORTAL_SLUG"] = "ops-secret99x"
os.environ["ALLOW_PUBLIC_SIGNUP"] = "false"

from fastapi.testclient import TestClient
import pytest

from app.database import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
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
            json={"email": "admin@packme.dev", "password": "TestAdminPass123!"},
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
        assert len(activity_ids) == 6
        assert "general_vacation" in activity_ids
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
