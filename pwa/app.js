const loginForm = document.getElementById("login-form");
const loginScreen = document.getElementById("login-screen");
const dashboardScreen = document.getElementById("dashboard-screen");

const usernameInput = document.getElementById("username");
const passwordInput = document.getElementById("password");
const loginButton = document.getElementById("login-button");
const loginMessage = document.getElementById("login-message");

const connectionStatus = document.getElementById("connection-status");
const displayUsername = document.getElementById("display-username");
const userRole = document.getElementById("user-role");

const API_BASE_URL = window.location.origin;

let accessToken = null;
let currentUser = null;
let syncInProgress = false;


// CONNECTION STATUS
function updateConnectionStatus() {
    const online = navigator.onLine;

    connectionStatus.textContent = online
        ? "ONLINE | Network available"
        : "OFFLINE | Local mode";

    connectionStatus.classList.toggle("offline", !online);

    const networkMode = document.getElementById("network-mode");

    if (networkMode) {
        networkMode.textContent = online ? "ONLINE" : "OFFLINE";
    }
}


// SHOW LOGIN SCREEN
function showLoginScreen() {
    loginScreen.classList.remove("hidden");
    dashboardScreen.classList.add("hidden");
}


// SHOW DASHBOARD
function showDashboard(user) {
    currentUser = user;

    loginScreen.classList.add("hidden");
    dashboardScreen.classList.remove("hidden");

    displayUsername.textContent = user.username;
    userRole.textContent = user.role;

    document.getElementById("dashboard-role").textContent = user.role;
    document.getElementById("platform-status").textContent = "ACTIVE";

    updateConnectionStatus();
}


// AUTOMATIC OFFLINE EVENT SYNC
async function syncPendingEvents() {
    if (!navigator.onLine || !accessToken || syncInProgress) {
        return;
    }

    if (!window.OfflineStorage) {
        console.error("Offline storage module is unavailable.");
        return;
    }

    syncInProgress = true;

    try {
        const pendingEvents =
            await window.OfflineStorage.getPendingEvents();

        if (pendingEvents.length === 0) {
            console.log("No pending offline events.");
            return;
        }

        console.log(
            `Starting sync for ${pendingEvents.length} pending event(s).`
        );

        for (const event of pendingEvents) {
            if (!navigator.onLine) {
                console.log("Connection lost. Remaining events retained.");
                break;
            }

            try {
                const response = await fetch(
                    `${API_BASE_URL}/api/offline/sync`,
                    {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json",
                            "Authorization": `Bearer ${accessToken}`
                        },
                        body: JSON.stringify({
                            event_id: event.event_id,
                            event_data: event.event_data,
                            created_at: event.created_at
                        })
                    }
                );

                const result = await response.json();

                if (!response.ok) {
                    console.error(
                        `Sync failed for ${event.event_id}:`,
                        result.detail || response.status
                    );

                    if (response.status === 401) {
                        console.error(
                            "Session expired. Please log in again."
                        );
                        break;
                    }

                    continue;
                }

                if (
                    result.sync_status === "SYNCED" ||
                    result.sync_status === "ALREADY_SYNCED"
                ) {
                    await window.OfflineStorage.markEventsSynced([
                        event.event_id
                    ]);

                    console.log(
                        "EVENT SYNCED:",
                        event.event_id,
                        result.sync_status
                    );
                }

            } catch (error) {
                console.error(
                    "Network sync failed. Event remains pending:",
                    event.event_id,
                    error
                );

                break;
            }
        }

        const remaining =
            await window.OfflineStorage.getPendingEvents();

        console.log(
            `Automatic sync finished. Pending events: ${remaining.length}`
        );

    } catch (error) {
        console.error("Offline sync manager error:", error);
    } finally {
        syncInProgress = false;
    }
}


// LOGIN
loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    if (!navigator.onLine) {
        loginMessage.textContent =
            "Internet or server connection is unavailable. Please connect to the server to log in.";
        return;
    }

    const username = usernameInput.value.trim();
    const password = passwordInput.value;

    if (!username || !password) {
        loginMessage.textContent = "Enter username and password.";
        return;
    }

    loginButton.disabled = true;
    loginButton.textContent = "Authenticating...";
    loginMessage.textContent = "";

    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Login failed.");
        }

        accessToken = data.access_token;

        showDashboard(data.user);
        await updateSyncDashboard();

        passwordInput.value = "";

        await syncPendingEvents();

    } catch (error) {
        loginMessage.textContent =
            error.message || "Unable to connect to the server.";
    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "SECURE LOGIN";
    }
});



// OFFLINE SYNC DASHBOARD
async function updateSyncDashboard() {
    if (!window.OfflineStorage) return;

    try {
        const events = await window.OfflineStorage.getAllEvents();

        const pending = events.filter(
            event => event.sync_status === "PENDING"
        ).length;

        const synced = events.filter(
            event => event.sync_status === "SYNCED"
        ).length;

        document.getElementById("total-offline-events").textContent =
            events.length;

        document.getElementById("pending-offline-events").textContent =
            pending;

        document.getElementById("synced-offline-events").textContent =
            synced;

        document.getElementById("last-sync-status").textContent =
            pending > 0 ? "PENDING" : (synced > 0 ? "SYNCED" : "NOT STARTED");

        const lastSyncedEvent = events
            .filter(event => event.synced_at)
            .sort((a, b) =>
                new Date(b.synced_at) - new Date(a.synced_at)
            )[0];

        document.getElementById("last-sync-time").textContent =
            lastSyncedEvent
                ? "Last synchronization: " +
                  new Date(lastSyncedEvent.synced_at).toLocaleString()
                : "Last synchronization: Not available";

    } catch (error) {
        console.error("Sync dashboard update failed:", error);
    }
}


// REFRESH SYNC DASHBOARD
document.getElementById("refresh-sync-status").addEventListener(
    "click",
    updateSyncDashboard
);

// LOGOUT
document.getElementById("logout-button").addEventListener("click", function () {
    accessToken = null;
    currentUser = null;

    usernameInput.value = "";
    passwordInput.value = "";
    loginMessage.textContent = "";

    showLoginScreen();
});


// NETWORK RECONNECTION
window.addEventListener("online", function () {
    updateConnectionStatus();
    syncPendingEvents();
    updateSyncDashboard();
});

window.addEventListener("offline", updateConnectionStatus);


// REGISTER SERVICE WORKER
if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
        navigator.serviceWorker.register("/pwa/service-worker.js")
            .then(function () {
                console.log("Service Worker registered.");
            })
            .catch(function (error) {
                console.log("Service Worker registration pending:", error);
            });
    });
}


// INITIAL SCREEN
updateConnectionStatus();
showLoginScreen();
