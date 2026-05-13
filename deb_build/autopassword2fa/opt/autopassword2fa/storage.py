import json
import os
import uuid
import keyring

CONFIG_DIR = os.path.expanduser("~/.config/autopassword2fa")
ACCOUNTS_FILE = os.path.join(CONFIG_DIR, "accounts.json")
SERVICE = "autopassword2fa"


def _ensure_dir():
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_accounts():
    """Returns list of {id, name, order}, sorted by order."""
    _ensure_dir()
    if not os.path.exists(ACCOUNTS_FILE):
        return []
    try:
        with open(ACCOUNTS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return sorted(data, key=lambda x: x.get("order", 0))
    except Exception:
        return []


def _save_meta(accounts):
    _ensure_dir()
    with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2, ensure_ascii=False)


def get_credentials(account_id):
    """Returns (fixed_password, totp_secret) from GNOME Keyring."""
    fixed = keyring.get_password(SERVICE, f"{account_id}:fixed") or ""
    secret = keyring.get_password(SERVICE, f"{account_id}:totp") or ""
    return fixed, secret


def save_account(name, fixed_password, totp_secret, account_id=None):
    """Create or update an account. Returns account_id."""
    accounts = load_accounts()
    if account_id is None:
        account_id = str(uuid.uuid4())
        accounts.append({"id": account_id, "name": name, "order": len(accounts)})
    else:
        for acc in accounts:
            if acc["id"] == account_id:
                acc["name"] = name
                break
    _save_meta(accounts)
    keyring.set_password(SERVICE, f"{account_id}:fixed", fixed_password)
    keyring.set_password(SERVICE, f"{account_id}:totp", totp_secret)
    return account_id


def delete_account(account_id):
    accounts = load_accounts()
    accounts = [a for a in accounts if a["id"] != account_id]
    for i, acc in enumerate(accounts):
        acc["order"] = i
    _save_meta(accounts)
    for key in ("fixed", "totp"):
        try:
            keyring.delete_password(SERVICE, f"{account_id}:{key}")
        except Exception:
            pass
