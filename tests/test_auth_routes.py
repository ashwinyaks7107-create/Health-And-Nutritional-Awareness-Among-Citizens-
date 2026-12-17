import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask, session
from werkzeug.security import check_password_hash, generate_password_hash

from app.routes.auth_routes import auth_bp, login, register


class AuthRouteTests(unittest.TestCase):
    def setUp(self):
        project_root = Path(__file__).resolve().parents[1]
        self.app = Flask(
            __name__,
            template_folder=str(project_root / "app" / "templates"),
        )
        self.app.secret_key = "test-secret"
        self.app.register_blueprint(auth_bp)
        self.app.add_url_rule("/", endpoint="home", view_func=lambda: "")
        self.app.add_url_rule(
            "/foods/", endpoint="food.food_list", view_func=lambda: ""
        )
        self.app.add_url_rule(
            "/awareness", endpoint="awareness", view_func=lambda: ""
        )
        self.app.add_url_rule(
            "/dashboard", endpoint="user.dashboard", view_func=lambda: ""
        )
        self.app.add_url_rule(
            "/homemaker", endpoint="user.homemaker_dashboard", view_func=lambda: ""
        )
        self.app.add_url_rule(
            "/admin", endpoint="admin.dashboard", view_func=lambda: ""
        )

    def test_registration_accepts_only_citizen_and_homemaker(self):
        for role_id, role_name in ((1, "Citizen"), (2, "Homemaker")):
            with self.subTest(role_name=role_name):
                form = {
                    "full_name": "Test Account",
                    "email": f"{role_name.lower()}@example.test",
                    "password": "test-password",
                    "role_name": role_name,
                }
                with self.app.test_request_context(
                    "/register", method="POST", data=form
                ), patch(
                    "app.routes.auth_routes.fetch_one",
                    side_effect=[None, {"role_id": role_id}],
                ), patch("app.routes.auth_routes.execute") as execute:
                    response = register()

                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.location, "/login")
                params = execute.call_args.args[1]
                self.assertEqual(params[:3], (role_id, "Test Account", form["email"]))
                self.assertTrue(check_password_hash(params[3], form["password"]))

    def test_registration_rejects_student_and_parent_and_hides_them(self):
        for role_name in ("Student", "Parent"):
            with self.subTest(role_name=role_name):
                form = {
                    "full_name": "Legacy Account",
                    "email": "legacy@example.test",
                    "password": "test-password",
                    "role_name": role_name,
                }
                with self.app.test_request_context(
                    "/register", method="POST", data=form
                ), patch("app.routes.auth_routes.fetch_one") as fetch_one, patch(
                    "app.routes.auth_routes.execute"
                ) as execute:
                    page = register()

                self.assertIn("Select a valid account type.", page)
                self.assertIn('value="Citizen" selected', page)
                self.assertIn('value="Homemaker"', page)
                self.assertNotIn(">Student</option>", page)
                self.assertNotIn(">Parent</option>", page)
                fetch_one.assert_not_called()
                execute.assert_not_called()

    def test_roles_keep_their_existing_login_dashboard_redirects(self):
        for role_name, expected_path in (
            ("Citizen", "/dashboard"),
            ("Homemaker", "/homemaker"),
            ("Student", "/dashboard"),
            ("Parent", "/dashboard"),
        ):
            with self.subTest(role_name=role_name):
                user = {
                    "user_id": 17,
                    "full_name": "Existing account",
                    "email": "legacy@example.test",
                    "password_hash": generate_password_hash("test-password"),
                    "is_active": True,
                    "role_name": role_name,
                }
                with self.app.test_request_context(
                    "/login",
                    method="POST",
                    data={"email": user["email"], "password": "test-password"},
                ), patch(
                    "app.routes.auth_routes.fetch_one", return_value=user
                ):
                    response = login()
                    current_role = session["role_name"]

                self.assertEqual(current_role, role_name)
                self.assertEqual(response.location, expected_path)

    def test_registration_form_defaults_to_citizen(self):
        with self.app.test_request_context("/register"):
            page = register()

        self.assertIn('value="Citizen" selected', page)
        self.assertIn('value="Homemaker"', page)
        self.assertNotIn(">Student</option>", page)
        self.assertNotIn(">Parent</option>", page)


if __name__ == "__main__":
    unittest.main()
