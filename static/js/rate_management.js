
// UC6：停車費率管理

document.addEventListener("DOMContentLoaded", function () {

    loadRatePolicies();

    document.getElementById("refreshBtn")
        .addEventListener("click", loadRatePolicies);

    document.getElementById("rateForm")
        .addEventListener("submit", addRatePolicy);

});


// 查詢所有停車費率
async function loadRatePolicies() {

    const rateResult = document.getElementById("rateResult");

    rateResult.textContent = "正在載入費率資料...";

    try {

        const response = await fetch("/api/rate-policies");
        const result = await response.json();

        if (!response.ok || !result.success) {
            rateResult.textContent = result.message || "查詢失敗";
            return;
        }

        if (result.data.length === 0) {
            rateResult.textContent = "目前沒有停車費率資料";
            return;
        }

        let html = `
            <table border="1" cellpadding="10">
                <thead>
                    <tr>
                        <th>費率編號</th>
                        <th>每小時費率</th>
                        <th>免費分鐘</th>
                        <th>每日最高收費</th>
                        <th>生效日期</th>
                        <th>失效日期</th>
                        <th>啟用狀態</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;

        result.data.forEach(rate => {

            html += `
                <tr>
                    <td>${rate.rate_id}</td>
                    <td>NT$ ${rate.hourly_rate}</td>
                    <td>${rate.free_minutes} 分鐘</td>
                    <td>NT$ ${rate.daily_cap}</td>
                    <td>${rate.effective_from}</td>
                    <td>${rate.effective_to || "無期限"}</td>
                    <td>${rate.is_active ? "啟用中" : "未啟用"}</td>
                    <td>
                        <button onclick="editRatePolicy(${rate.rate_id})">
                            修改
                        </button>

                        ${
                            rate.is_active
                                ? "目前使用中"
                                : `<button onclick="activateRatePolicy(${rate.rate_id})">
                                       啟用
                                   </button>`
                        }
                    </td>
                </tr>
            `;

        });

        html += `
                </tbody>
            </table>
        `;

        rateResult.innerHTML = html;

    } catch (error) {

        console.error("查詢費率錯誤：", error);
        rateResult.textContent = "系統發生錯誤，請稍後再試";

    }

}


// 新增停車費率
async function addRatePolicy(event) {

    event.preventDefault();

    const data = {
        hourly_rate: document.getElementById("hourly_rate").value,
        free_minutes: document.getElementById("free_minutes").value,
        daily_cap: document.getElementById("daily_cap").value,
        effective_from: document.getElementById("effective_from").value,
        effective_to: document.getElementById("effective_to").value || null
    };

    await saveRatePolicy(data, "POST", "/api/rate-policies");

}


// 修改停車費率
async function editRatePolicy(rateId) {

    const response = await fetch("/api/rate-policies");
    const result = await response.json();

    if (!response.ok || !result.success) {
        alert("無法取得費率資料");
        return;
    }

    const rate = result.data.find(item => item.rate_id === rateId);

    if (!rate) {
        alert("找不到指定費率");
        return;
    }

    const hourlyRate = prompt("請輸入每小時費率：", rate.hourly_rate);
    if (hourlyRate === null) return;

    const freeMinutes = prompt("請輸入免費停車分鐘：", rate.free_minutes);
    if (freeMinutes === null) return;

    const dailyCap = prompt("請輸入每日最高收費：", rate.daily_cap);
    if (dailyCap === null) return;

    const effectiveFrom = prompt("請輸入生效日期（YYYY-MM-DD）：", rate.effective_from);
    if (effectiveFrom === null) return;

    const effectiveTo = prompt("請輸入失效日期（YYYY-MM-DD，留空代表無期限）：", rate.effective_to || "");
    if (effectiveTo === null) return;

    const data = {
        hourly_rate: hourlyRate,
        free_minutes: freeMinutes,
        daily_cap: dailyCap,
        effective_from: effectiveFrom,
        effective_to: effectiveTo || null
    };

    await saveRatePolicy(
        data,
        "PUT",
        `/api/rate-policies/${rateId}`
    );

}


// 啟用停車費率
async function activateRatePolicy(rateId) {

    const confirmed = confirm("確定要啟用這筆停車費率嗎？");

    if (!confirmed) return;

    try {

        const response = await fetch(
            `/api/rate-policies/${rateId}/activate`,
            {
                method: "POST"
            }
        );

        const result = await response.json();

        alert(result.message);

        if (response.ok && result.success) {
            loadRatePolicies();
        }

    } catch (error) {

        console.error("啟用費率錯誤：", error);
        alert("系統發生錯誤");

    }

}


// 共用新增及修改費率功能
async function saveRatePolicy(data, method, url) {

    try {

        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        document.getElementById("message").textContent = result.message;

        if (response.ok && result.success) {

            document.getElementById("rateForm").reset();

            loadRatePolicies();

        }

    } catch (error) {

        console.error("儲存費率錯誤：", error);

        document.getElementById("message").textContent =
            "系統發生錯誤，請稍後再試";

    }

}
