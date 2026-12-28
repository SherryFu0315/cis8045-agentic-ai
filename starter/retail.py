"""Northline Desk. Synthetic sources and read-only tools. No customer data."""
import re
import sqlite3

METHODS = ("original_payment", "store_credit")

# All dates and durations are fixed teaching facts. There is no system clock dependency.
ORDERS = [
    ("N1001", "Reading lamp", "standard", 14, "Delivered", 4200),
    ("N1002", "Reading lamp", "standard", 45, "Delivered", 4200),
    ("N1003", "Shelf kit", "clearance", 8, "Delivered", 2600),
    ("N1004", "Floor mat", "standard", 30, "Delivered", 3100),
    ("N1005", "Desk tray", "standard", None, "In transit", 1900),
]
# source, category, version, current, rule in days, controlled passage
DOCUMENTS = [
    ("STD-v1", "standard", 1, 0, 60,
     "Standard orders were returnable within 60 days of delivery. Retired."),
    ("STD-v2", "standard", 2, 1, 30,
     "Standard orders qualify for a return request through day 30 after delivery, inclusive."),
    ("CLR-v1", "clearance", 1, 1, 0,
     "Clearance orders are final sale. No return request is allowed."),
    ("SHIP-v1", "delivery", 1, 1, 0,
     "Wait for delivery before requesting a return."),
    ("NOTE-v1", "care", 1, 1, 0,
     "Return a reading lamp to its packaging before storage."),
]

TOOLS = [
    {"name": "lookup_order",
     "description": "Read the synthetic order by ID to get status, category and elapsed days.",
     "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}},
                     "required": ["order_id"], "additionalProperties": False}},
    {"name": "retrieve_policy",
     "description": "Retrieve the current return passage for the category from the order.",
     "inputSchema": {"type": "object", "properties": {"category": {"type": "string"}},
                     "required": ["category"], "additionalProperties": False}},
    {"name": "preview_return",
     "description": "Check eligibility and preview an internal request. Makes no change.",
     "inputSchema": {"type": "object",
                     "properties": {"order_id": {"type": "string"},
                                    "method": {"type": "string", "enum": list(METHODS)}},
                     "required": ["order_id", "method"], "additionalProperties": False}},
]


class Retail:
    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE orders(order_id TEXT PRIMARY KEY, item TEXT, category TEXT,
                 days INTEGER, status TEXT, amount_cents INTEGER);
            CREATE TABLE docs(source TEXT PRIMARY KEY, category TEXT, version INTEGER,
                 active INTEGER, max_days INTEGER, passage TEXT);
        """)
        self.db.executemany("INSERT INTO orders VALUES(?,?,?,?,?,?)", ORDERS)
        self.db.executemany("INSERT INTO docs VALUES(?,?,?,?,?,?)", DOCUMENTS)
        self.db.commit()
        self.db.execute("PRAGMA query_only = ON")

    def close(self):
        self.db.close()

    def lookup_order(self, order_id):
        row = self.db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        return dict(row) if row else {"error": "Order unavailable"}

    def retrieve_policy(self, category):
        # Filter out superseded sources first. Within the matching category,
        # rank by lexical overlap and version. This small corpus needs no embeddings.
        query = set(re.findall(r"[a-z]+", f"{category} return request".lower()))
        rows = self.db.execute(
            "SELECT * FROM docs WHERE active = 1 AND category = ?", (category,)).fetchall()
        ranked = sorted(rows, key=lambda r: (
            len(query & set(re.findall(r"[a-z]+", r["passage"].lower()))), r["version"]),
            reverse=True)
        if not ranked:
            return {"error": "No current policy"}
        return {k: ranked[0][k] for k in ("source", "category", "passage", "max_days")}

    def preview_return(self, order_id, method):
        if method not in METHODS:
            raise ValueError("Unknown method")
        order = self.lookup_order(order_id)
        if "error" in order:
            return order
        rule = self.retrieve_policy(order["category"])
        if "error" in rule:
            return rule
        if order["status"] != "Delivered":
            shipping = self.retrieve_policy("delivery")
            return {"eligible": False, "reason": shipping["passage"], "source": shipping["source"]}
        if rule["max_days"] == 0:
            reason = "This item is final sale."
        elif order["days"] > rule["max_days"]:
            reason = f'The {rule["max_days"]}-day window has closed.'
        else:
            return {"eligible": True, "order_id": order_id, "method": method,
                    "source": rule["source"], "amount_cents": order["amount_cents"]}
        return {"eligible": False, "reason": reason, "source": rule["source"]}

    def call(self, name, args):
        schema = next((row["inputSchema"] for row in TOOLS if row["name"] == name), None)
        if not schema or not isinstance(args, dict) or set(args) != set(schema["required"]):
            raise ValueError("Use a listed tool and its exact argument names.")
        if any(type(v) is not str or not 1 <= len(v) <= 32 for v in args.values()):
            raise ValueError("Use short string arguments.")
        method = {"lookup_order": self.lookup_order, "retrieve_policy": self.retrieve_policy,
                  "preview_return": self.preview_return}[name]
        return method(**args)
