import os

os.environ["DATABASE_URL"] = "sqlite:///./test_packme.db"
os.environ["JWT_SECRET"] = "test-secret-key-at-least-32-characters-long"
os.environ["ADMIN_EMAIL"] = "admin@packme.local"
os.environ["ADMIN_PASSWORD"] = "TestAdminPass123!"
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
        # 1. Health check
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        # 2. Public signup is disabled by default
        reg = client.post(
            "/api/auth/register",
            json={"email": "outsider@example.com", "password": "Password123!", "display_name": "Outsider"},
        )
        assert reg.status_code == 403

        # 3. Admin login succeeds
        login = client.post(
            "/api/auth/login",
            json={"email": "admin@packme.local", "password": "TestAdminPass123!"},
        )
        assert login.status_code == 200
        assert login.json()["role"] == "admin"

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
        assert preview.json()["total_items"] > 35

        # 6. Fork composed Ski preset into a Personal Master List + launch Ski Trip #1
        fork = client.post(
            "/api/master-lists/from-presets",
            json={
                "activity": "ski",
                "gender": "male",
                "age_group": "adult",
                "with_kids": False,
                "lang": "en",
                "title": "My Personal Ski List",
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

        # 7. Smart Sync-Back: adding an item to Ski Trip #1 with sync_to_master=True adds it to Ski Master List too
        added = client.post(
            f"/api/trips/{ski_trip_1_id}/items",
            json={
                "text": "Custom Ski Boots Bag",
                "category": "flight",
                "note": "Checked luggage",
                "sync_to_master": True,
            },
        )
        assert added.status_code == 201
        added_item_id = added.json()["id"]

        updated_master = client.get(f"/api/master-lists/{ski_master_id}").json()
        assert updated_master["item_count"] == initial_master_count + 1
        assert any(i["text"] == "Custom Ski Boots Bag" for i in updated_master["items"])

        # Deleting with sync_to_master=true removes it from both Trip and Master List
        del_res = client.delete(f"/api/items/{added_item_id}?sync_to_master=true")
        assert del_res.status_code == 204
        assert client.get(f"/api/master-lists/{ski_master_id}").json()["item_count"] == initial_master_count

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

        # 10. Multi-user isolation: second user cannot access admin's trips or master lists
        new_user = client.post(
            "/api/admin/users",
            json={
                "email": "family@packme.local",
                "password": "FamilyPass123!",
                "display_name": "Family Member",
                "role": "user",
            },
        )
        assert new_user.status_code == 201

        client.post("/api/auth/logout")
        login2 = client.post(
            "/api/auth/login",
            json={"email": "family@packme.local", "password": "FamilyPass123!"},
        )
        assert login2.status_code == 200
        # User 2 cannot access admin's trips/masters, gets clean general starter (NOT admin's private 43 items),
        # and does not receive private classic_* keys from /api/presets/translations
        assert client.get(f"/api/trips/{trip_id}").status_code == 404
        assert client.get(f"/api/master-lists/{ski_master_id}").status_code == 404
        assert client.get("/api/admin/users").status_code == 403

        user2_masters = client.get("/api/master-lists").json()
        assert len(user2_masters) == 1
        assert user2_masters[0]["activity_tag"] == "general_vacation"
        assert user2_masters[0]["item_count"] != 43

        user2_translations = client.get("/api/presets/translations").json()
        assert not any(k.startswith("classic_") for k in user2_translations)
