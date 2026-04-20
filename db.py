from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
 
def get_collection():
    """Connect to MongoDB and return the expenses collection."""
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
        client.admin.command("ping")  # Test connection
        db = client["expense_tracker_db"]
        return db["expenses"]
    except ConnectionFailure:
        # Fallback: use a lightweight in-memory mock so the app works without MongoDB
        print("[WARNING] MongoDB not reachable. Using in-memory storage (data won't persist).")
        return InMemoryCollection()
 
 
class InMemoryCollection:
    """Minimal MongoDB-compatible in-memory collection for demo/offline use."""
 
    def __init__(self):
        self._data = []
        self._counter = 0
 
    def _new_id(self):
        import uuid
        return str(uuid.uuid4())
 
    def insert_one(self, doc):
        doc = dict(doc)
        doc["_id"] = self._new_id()
        self._data.append(doc)
        class R:
            inserted_id = doc["_id"]
        return R()
 
    def find(self, query=None, projection=None):
        results = list(self._data)
        if query:
            results = [d for d in results if self._match(d, query)]
        if projection:
            excluded = {k for k, v in projection.items() if v == 0}
            results = [{k: v for k, v in d.items() if k not in excluded} for d in results]
        return results
 
    def find_one(self, query):
        for d in self._data:
            if self._match(d, query):
                return dict(d)
        return None
 
    def delete_one(self, query):
        for i, d in enumerate(self._data):
            if self._match(d, query):
                self._data.pop(i)
                return
    
    def update_one(self, query, update):
        for d in self._data:
            if self._match(d, query):
                if "$set" in update:
                    d.update(update["$set"])
                return
 
    def count_documents(self, query=None):
        if not query:
            return len(self._data)
        return sum(1 for d in self._data if self._match(d, query))
 
    def _match(self, doc, query):
        for k, v in query.items():
            if doc.get(k) != v:
                return False
        return True
 
    def distinct(self, field):
        return list({d[field] for d in self._data if field in d})