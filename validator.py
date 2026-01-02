import sqlite3

class Validator:
    def __init__(self, db_path="mile.db"):
        self.db_path = db_path

    def validate_proposal(self, proposal):
        """
        In a real scenario, this would perform statistical significance checks.
        For MVP, it simply re-runs the SQL and confirms the value.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute(proposal['sql'])
            result = cursor.fetchone()
            # Simple existence check for MVP
            is_valid = result is not None
            return {
                "is_valid": is_valid,
                "verified_data": result,
                "proposal": proposal
            }
        except Exception as e:
            return {"is_valid": False, "error": str(e)}
        finally:
            conn.close()

if __name__ == "__main__":
    # Test validator
    val = Validator()
    mock_proposal = {
        "law": "Test",
        "description": "Test proposal",
        "sql": "SELECT COUNT(*) FROM business_data"
    }
    print(val.validate_proposal(mock_proposal))
