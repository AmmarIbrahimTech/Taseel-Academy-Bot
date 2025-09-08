import pandas as pd

def normalize_email(s: str) -> str:
    return (s or "").strip().lower().replace(" ", "")

class StudentsData:
    def __init__(self, file_path: str):
        """Load the CSV/Excel once."""
        # If you're using CSV now, keep read_csv. If you switch to Excel, use read_excel.
        self.df = pd.read_excel(file_path)
        # Normalize email column once so lookups are consistent
        if "Email" in self.df.columns:
            self.df["Email"] = self.df["Email"].astype(str).map(normalize_email)

    def get_cell_2_by_cell_1(self, column_1: str, cell_1, column_2: str):
        """Generic: given (column_1 == cell_1), return first value from column_2 or None."""
        matches = self.df.loc[self.df[column_1] == cell_1, column_2]
        return matches.iloc[0] if not matches.empty else None

    # ===== Example getter (complete) =====
    def get_name_by_email(self, email: str):
        email = normalize_email(email)
        return self.get_cell_2_by_cell_1("Email", email, "Name")

    # ===== Your turn: copy the same pattern below =====
    def get_certificate_name_by_email(self, email: str):
        email = normalize_email(email)
        return self.get_cell_2_by_cell_1("Email", email, "certificate_name")
        
    def get_Tamhidi_certificate_id_by_email(self, email: str):
        email = normalize_email(email)
        val = self.get_cell_2_by_cell_1("Email", email, "tamhidi_cer_ID")
        try: 
            return int(val) if val is not None else None
        except (TypeError, ValueError): 
            return None


    def get_Tmhidi_grade_by_email(self, email: str):
        email = normalize_email(email)
        val = self.get_cell_2_by_cell_1("Email", email, "Tamhidi_grade")
        try:
            return int(val) if val is not None else None
        except (TypeError, ValueError):
            return None

    def get_level_1_grade_by_email(self, email: str):
        email = normalize_email(email)
        val = self.get_cell_2_by_cell_1("Email", email, "level_1_grade")
        try:
            return int(val) if val is not None else None
        except (TypeError, ValueError):
            return None

    def get_Tamhidi_status_by_email(self, email: str):
        email = normalize_email(email)
        return self.get_cell_2_by_cell_1("Email", email, "Tamhidi_status")

    def get_level_1_status_by_email(self, email: str):
        email = normalize_email(email)
        return self.get_cell_2_by_cell_1("Email", email, "level_1_status")

    def is_blocked(self,email:str):
        status = self.get_Tamhidi_status_by_email(email)
        return status == "blocked"

    def get_telegram_user_name_by_email(self, email: str):
        email = normalize_email(email)
        return self.get_cell_2_by_cell_1("Email", email, "Telegram_user_name")

    def find_correct_email_if_wrong(self, email: str):
        email = normalize_email(email)
        mask = self.df["wrong_email"].apply(
            lambda val: isinstance(val, list) and email in [normalize_email(e) for e in val]
            or isinstance(val, str) and email in val
        )
        if mask.any():
            row = self.df.loc[mask].iloc[0]
            return row["Email"]
        return None
