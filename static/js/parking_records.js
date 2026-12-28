
// UC5：查詢車輛進出紀錄

document.getElementById("refreshBtn").addEventListener("click", loadParkingRecords);

// 頁面載入時自動查詢
document.addEventListener("DOMContentLoaded", loadParkingRecords);


// 查詢所有車輛進出紀錄
async function loadParkingRecords() {

    const message = document.getElementById("message");
    const recordsResult = document.getElementById("recordsResult");

    message.textContent = "正在載入資料...";
    recordsResult.innerHTML = "";

    try {

        const response = await fetch("/api/parking/records", {
            method: "GET"
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            message.textContent = result.message || "查詢失敗";
            return;
        }

        // 沒有資料
        if (result.data.length === 0) {
            message.textContent = "目前沒有車輛進出紀錄";
            return;
        }

        message.textContent = `查詢成功，共 ${result.data.length} 筆紀錄`;

        // 建立表格
        let html = `
            <table border="1" cellpadding="10">
                <thead>
                    <tr>
                        <th>紀錄編號</th>
                        <th>車牌號碼</th>
                        <th>車輛類型</th>
                        <th>進場時間</th>
                        <th>出場時間</th>
                        <th>停車時間</th>
                        <th>停車金額</th>
                        <th>付款狀態</th>
                        <th>停車狀態</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
        `;

        result.data.forEach(record => {

            const exitTime = record.exit_time || "尚未離場";

            const parkingMinutes =
                record.parking_minutes !== null
                    ? `${record.parking_minutes} 分鐘`
                    : "計算中";

            const amount =
                record.amount !== null
                    ? `NT$ ${record.amount}`
                    : "尚未計算";

            html += `
                <tr>
                    <td>${record.record_id}</td>
                    <td>${record.plate_number}</td>
                    <td>${record.vehicle_type || "-"}</td>
                    <td>${record.entry_time}</td>
                    <td>${exitTime}</td>
                    <td>${parkingMinutes}</td>
                    <td>${amount}</td>
                    <td>${record.payment_status}</td>
                    <td>${record.status}</td>
                    <td>
                        ${
                            record.status === "PARKING"
                                ? record.payment_status === "PAID"
                                    ? `<button onclick="exitVehicle(${record.record_id})">車輛出場</button>`
                                    : "尚未付款"
                                : "已離場"
                        }
                    </td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        recordsResult.innerHTML = html;

    } catch (error) {

        console.error("查詢車輛進出紀錄錯誤：", error);
        message.textContent = "系統發生錯誤，請稍後再試";

    }
}

// UC5：執行車輛出場
async function exitVehicle(recordId) {

    const confirmExit = confirm("確定要讓這輛車出場嗎？");

    if (!confirmExit) {
        return;
    }

    try {

        const response = await fetch("/api/parking/exit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                record_id: recordId
            })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            alert(result.message || "車輛出場失敗");
            return;
        }

        const data = result.data;

        alert(
            "車輛出場成功！\n" +
            "車牌號碼：" + data.plate_number + "\n" +
            "停車時間：" + data.parking_minutes + " 分鐘\n" +
            "停車金額：NT$ " + data.amount
        );

        // 重新載入紀錄
        loadParkingRecords();

    } catch (error) {

        console.error("車輛出場錯誤：", error);
        alert("系統發生錯誤，請稍後再試");

    }
}