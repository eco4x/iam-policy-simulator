import unittest

from iam_simulator.core import IAMError, IAMStore


class IAMStoreTests(unittest.TestCase):
    def setUp(self):
        self.iam = IAMStore()
        self.iam.create_role("analyst")
        self.iam.grant_permission("analyst", "reports:read")
        self.iam.create_user("alice")
        self.iam.assign_role("alice", "analyst")

    def test_assigned_permission_is_granted(self):
        self.assertTrue(self.iam.check_access("alice", "reports:read"))

    def test_unassigned_permission_is_denied(self):
        self.assertFalse(self.iam.check_access("alice", "reports:delete"))

    def test_unknown_user_is_denied(self):
        self.assertFalse(self.iam.check_access("ghost", "reports:read"))

    def test_disabled_user_is_denied(self):
        self.iam.set_user_active("alice", False)
        self.assertFalse(self.iam.check_access("alice", "reports:read"))

    def test_permission_revocation_takes_effect(self):
        self.iam.revoke_permission("analyst", "reports:read")
        self.assertFalse(self.iam.check_access("alice", "reports:read"))

    def test_role_revocation_takes_effect(self):
        self.iam.revoke_role("alice", "analyst")
        self.assertFalse(self.iam.check_access("alice", "reports:read"))

    def test_empty_username_is_rejected(self):
        with self.assertRaises(IAMError):
            self.iam.create_user("   ")

    def test_non_text_name_is_rejected(self):
        with self.assertRaises(IAMError):
            self.iam.create_user(None)

    def test_duplicate_assignment_is_rejected(self):
        with self.assertRaises(IAMError):
            self.iam.assign_role("alice", "analyst")

    def test_decision_explains_grant_and_role(self):
        result = self.iam.explain_access("alice", "reports:read")
        self.assertEqual(result["allowed"], True)
        self.assertEqual(result["matched_role"], "analyst")
        self.assertIn("granted by", result["reason"])

    def test_disabled_decision_explains_denial(self):
        self.iam.set_user_active("alice", False)
        result = self.iam.explain_access("alice", "reports:read")
        self.assertEqual(result["allowed"], False)
        self.assertIn("disabled", result["reason"])

    def test_unknown_identity_explains_deny_by_default(self):
        result = self.iam.explain_access("ghost", "reports:read")
        self.assertEqual(result["allowed"], False)
        self.assertIn("denied by default", result["reason"])

    def test_audit_events_are_recorded(self):
        self.iam.check_access("alice", "reports:read")
        self.assertTrue(any(event["action"] == "access_check"
                            for event in self.iam.audit_log))


if __name__ == "__main__":
    unittest.main()
