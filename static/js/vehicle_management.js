
// ==============================
// UC7 車輛管理前端
// ==============================

let vehicles = [];


// 頁面載入時取得車輛資料
document.addEventListener("DOMContentLoaded", function () {
    loadVehicles();

    document.getElementById("vehicleForm")
        .addEventListener("submit", addVehicle);

    document.getElementById("searchButton")
        .addEventListener("click", searchVehicle);

    document.getElementById("resetButton")
        .addEventListener("click", resetSearch);
});


// 查詢所有車輛
async function loadVehicles() {
    const tableBody = document.getElementById("vehicleTableBody");

    try {
        const response = await fetch("/api/vehicles");
        const result = await response.json();

        if (!result.success) {
            throw new Error(result.message);
        }

        vehicles = result.data;
        displayVehicles(vehicles);

    } catch (error) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="7">載入失敗：${error.message}</td>
            </tr>
        `;
    }
}


// 顯示車輛資料
function displayVehicles(data) {
    const tableBody = document.getElementById("vehicleTableBody");

    tableBody.innerHTML = "";

    if (data.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="7">查無車輛資料</td>
            </tr>
        `;
        return;
    }

    data.forEach(vehicle => {
        const row = document.createElement("tr");

        const statusText = vehicle.is_active === 1
            ? "啟用"
            : "停用";

        const actionText = vehicle.is_active === 1
            ? "停用"
            : "啟用";

        const toggleValue = vehicle.is_active === 1 ? 0 : 1;

        row.innerHTML = `
            <td>${vehicle.vehicle_id}</td>
            <td>${escapeHTML(vehicle.plate_number)}</td>
            <td>${escapeHTML(vehicle.vehicle_type || "")}</td>
            <td>${escapeHTML(vehicle.owner_note || "")}</td>
            <td>${escapeHTML(vehicle.created_at || "")}</td>
            <td>${statusText}</td>
            <td>
                <button onclick="editVehicle(${vehicle.vehicle_id})">
                    編輯
                </button>

                <button onclick="changeStatus(
                    ${vehicle.vehicle_id},
                    ${toggleValue}
                )">
                    ${actionText}
                </button>
            </td>
        `;

        tableBody.appendChild(row);
    });
}


// HTML 特殊字元處理
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (char) {
        return {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[char];
    });
}


// 新增車輛
async function addVehicle(event) {
    event.preventDefault();

    const plateNumber = document.getElementById("plate_number").value;
    const vehicleType = document.getElementById("vehicle_type").value;
    const ownerNote = document.getElementById("owner_note").value;

    const message = document.getElementById("formMessage");

    try {
        const response = await fetch("/api/vehicles", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                plate_number: plateNumber,
                vehicle_type: vehicleType,
                owner_note: ownerNote
            })
        });

        const result = await response.json();

        message.textContent = result.message;

        if (!result.success) {
            return;
        }

        document.getElementById("vehicleForm").reset();

        await loadVehicles();

    } catch (error) {
        message.textContent = "新增失敗：" + error.message;
    }
}


// 搜尋車輛
function searchVehicle() {
    const keyword = document.getElementById("searchInput")
        .value.trim().toUpperCase();

    const filteredVehicles = vehicles.filter(vehicle =>
        vehicle.plate_number.toUpperCase().includes(keyword)
    );

    displayVehicles(filteredVehicles);
}


// 顯示全部車輛
function resetSearch() {
    document.getElementById("searchInput").value = "";
    displayVehicles(vehicles);
}


// 編輯車輛
async function editVehicle(vehicleId) {
    const vehicle = vehicles.find(
        item => item.vehicle_id === vehicleId
    );

    if (!vehicle) {
        alert("找不到車輛資料");
        return;
    }

    const plateNumber = prompt("請輸入車牌號碼：", vehicle.plate_number);

    if (plateNumber === null) return;

    const vehicleType = prompt("請輸入車輛類型（汽車／機車）：", vehicle.vehicle_type);

    if (vehicleType === null) return;

    const ownerNote = prompt("請輸入車主備註：", vehicle.owner_note || "");

    if (ownerNote === null) return;

    try {
        const response = await fetch(`/api/vehicles/${vehicleId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                plate_number: plateNumber,
                vehicle_type: vehicleType,
                owner_note: ownerNote
            })
        });

        const result = await response.json();

        alert(result.message);

        if (result.success) {
            await loadVehicles();
        }

    } catch (error) {
        alert("修改失敗：" + error.message);
    }
}


// 啟用／停用車輛
async function changeStatus(vehicleId, isActive) {
    const action = isActive === 1 ? "啟用" : "停用";

    if (!confirm(`確定要${action}這台車輛嗎？`)) {
        return;
    }

    try {
        const response = await fetch(`/api/vehicles/${vehicleId}/status`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                is_active: isActive
            })
        });

        const result = await response.json();

        alert(result.message);

        if (result.success) {
            await loadVehicles();
        }

    } catch (error) {
        alert("操作失敗：" + error.message);
    }
}
