const DB_NAME = "DefenceAI_OfflineDB";
const DB_VERSION = 1;
const STORE_NAME = "pending_events";

function openOfflineDB() {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open(DB_NAME, DB_VERSION);

        request.onupgradeneeded = function (event) {
            const db = event.target.result;

            if (!db.objectStoreNames.contains(STORE_NAME)) {
                db.createObjectStore(STORE_NAME, {
                    keyPath: "event_id"
                });
            }
        };

        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
    });
}

async function saveOfflineEvent(eventData) {
    const db = await openOfflineDB();

    const event = {
        event_id: crypto.randomUUID(),
        event_data: eventData,
        created_at: new Date().toISOString(),
        sync_status: "PENDING"
    };

    return new Promise((resolve, reject) => {
        const transaction = db.transaction(STORE_NAME, "readwrite");

        transaction.objectStore(STORE_NAME).add(event);

        transaction.oncomplete = () => {
            db.close();
            resolve(event);
        };

        transaction.onerror = () => {
            db.close();
            reject(transaction.error);
        };
    });
}

async function getPendingEvents() {
    const db = await openOfflineDB();

    return new Promise((resolve, reject) => {
        const transaction = db.transaction(STORE_NAME, "readonly");
        const request = transaction.objectStore(STORE_NAME).getAll();

        request.onsuccess = () => {
            db.close();

            const pendingEvents = request.result.filter(
                event => event.sync_status === "PENDING"
            );

            resolve(pendingEvents);
        };

        request.onerror = () => {
            db.close();
            reject(request.error);
        };
    });
}


async function getAllEvents() {
    const db = await openOfflineDB();

    return new Promise((resolve, reject) => {
        const transaction = db.transaction(STORE_NAME, "readonly");
        const request = transaction.objectStore(STORE_NAME).getAll();

        request.onsuccess = () => {
            db.close();
            resolve(request.result);
        };

        request.onerror = () => {
            db.close();
            reject(request.error);
        };
    });
}

async function markEventsSynced(eventIds) {
    const db = await openOfflineDB();

    return new Promise((resolve, reject) => {
        const transaction = db.transaction(STORE_NAME, "readwrite");
        const store = transaction.objectStore(STORE_NAME);

        for (const eventId of eventIds) {
            const request = store.get(eventId);

            request.onsuccess = () => {
                const event = request.result;

                if (event) {
                    event.sync_status = "SYNCED";
                    event.synced_at = new Date().toISOString();
                    store.put(event);
                }
            };
        }

        transaction.oncomplete = () => {
            db.close();
            resolve(true);
        };

        transaction.onerror = () => {
            db.close();
            reject(transaction.error);
        };

        transaction.onabort = () => {
            db.close();
            reject(transaction.error);
        };
    });
}

window.OfflineStorage = {
    saveOfflineEvent,
    getPendingEvents,
    getAllEvents,
    markEventsSynced
};
