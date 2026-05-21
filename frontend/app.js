const API_URL = "http://localhost:8000";

// --- UI TOGGLES ---
function showSignUp() {
    document.getElementById('login-section').classList.add("hidden");
    document.getElementById('signup-section').classList.remove("hidden");
    document.getElementById('login-msg').innerText = ""; 
}

function showLogin() {
    document.getElementById('signup-section').classList.add("hidden");
    document.getElementById('login-section').classList.remove("hidden");
    document.getElementById('signup-msg').innerText = ""; 
}

// --- CORE FUNCTIONS ---

// 1. SIGN UP
async function signup() {
    const username = document.getElementById('signup-username').value;
    const email = document.getElementById('signup-email').value;
    const password = document.getElementById('signup-password').value;
    const msgBox = document.getElementById('signup-msg');

    if(!username || !email || !password) {
        msgBox.innerText = "All fields are required!";
        return;
    }

    const payload = {
        username: username,
        email: email,
        password: password,
        full_name: "" 
    };

    try {
        const response = await fetch(`${API_URL}/users/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            alert("Account created successfully! You can now log in.");
            document.getElementById('signup-username').value = "";
            document.getElementById('signup-email').value = "";
            document.getElementById('signup-password').value = "";
            showLogin(); 
        } else {
            const data = await response.json();
            msgBox.innerText = data.detail; 
        }
    } catch (error) {
        msgBox.innerText = "Server is not running!";
    }
}

// 2. LOGIN
async function login() {
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    const msgBox = document.getElementById('login-msg');

    const formData = new URLSearchParams();
    formData.append("username", username);
    formData.append("password", password);

    try {
        const response = await fetch(`${API_URL}/token`, {
            method: "POST",
            headers: { "Content-Type": "application/x-www-form-urlencoded" },
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            localStorage.setItem("token", data.access_token); 
            
            document.getElementById('login-section').classList.add("hidden");
            document.getElementById('vault-section').classList.remove("hidden");
            
            loadVault();
        } else {
            msgBox.innerText = "Invalid username or password!";
        }
    } catch (error) {
        msgBox.innerText = "Server is not running!";
    }
}

// 3. LOAD VAULT
async function loadVault() {
    const token = localStorage.getItem("token");
    const fileListDiv = document.getElementById('file-list');
    fileListDiv.innerHTML = "<p>Loading files...</p>";

    const response = await fetch(`${API_URL}/vault`, {
        method: "GET",
        headers: { "Authorization": `Bearer ${token}` } 
    });

    if (response.ok) {
        const data = await response.json();
        document.getElementById('welcome-msg').innerText = data.message;
        fileListDiv.innerHTML = ""; 

        if (data.your_secret_files.length === 0) {
            fileListDiv.innerHTML = "<p style='color: gray;'>Your vault is empty.</p>";
            return;
        }

        data.your_secret_files.forEach(file => {
            const fileRow = document.createElement("div");
            fileRow.className = "file-item";
            fileRow.innerHTML = `
                <span>📁 ${file.filename}</span>
                <div class="file-actions">
                    <button class="download-btn" onclick="downloadFile('${file.id}', '${file.filename}')">Download</button>
                    <button class="danger-btn" onclick="deleteFile('${file.id}')">Delete</button>
                </div>
            `;
            fileListDiv.appendChild(fileRow);
        });
    }
}

// 4. UPLOAD
async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    if (fileInput.files.length === 0) return alert("Please select a file first.");

    const token = localStorage.getItem("token");
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    await fetch(`${API_URL}/upload/`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` }, 
        body: formData
    });

    fileInput.value = ""; 
    loadVault(); 
}

// 5. DOWNLOAD
async function downloadFile(id, filename) {
    const token = localStorage.getItem("token");
    
    const response = await fetch(`${API_URL}/download/${id}`, {
        method: "GET",
        headers: { "Authorization": `Bearer ${token}` }
    });

    if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
    } else {
        alert("Failed to download file.");
    }
}

// 6. DELETE
async function deleteFile(id) {
    if(!confirm("Are you sure you want to delete this file?")) return;

    const token = localStorage.getItem("token");
    await fetch(`${API_URL}/delete/${id}`, {
        method: "DELETE",
        headers: { "Authorization": `Bearer ${token}` }
    });

    loadVault(); 
}

// 7. LOGOUT
function logout() {
    localStorage.removeItem("token");
    document.getElementById('vault-section').classList.add("hidden");
    document.getElementById('login-section').classList.remove("hidden");
    
    document.getElementById('login-username').value = "";
    document.getElementById('login-password').value = "";
    document.getElementById('login-msg').innerText = "";
}

// 8. AUTO-LOGIN ON LOAD
window.onload = function() {
    if(localStorage.getItem("token")) {
        document.getElementById('login-section').classList.add("hidden");
        document.getElementById('vault-section').classList.remove("hidden");
        loadVault();
    }
}