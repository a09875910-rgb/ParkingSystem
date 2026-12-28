// UC4：查詢繳費紀錄

document.getElementById("searchBtn").addEventListener("click", searchHistory);

// 查詢繳費紀錄
async function searchHistory() {
    const plateNumber = document.getElementById("plateNumber").value.trim();
    const message = document.getElementById("message");
    const historyResult = document.getElementById("historyResult");

    // 清空舊資料
    message.textContent = "";
    historyResult.innerHTML = "";

    // 檢查車牌是否空白
    if (!plateNumber) {
        message.textContent = "請輸入車牌號碼";
        return;
    }

    try {
        const response = await fetch("/api/payment/history", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                plate_number: plateNumber
            })
        });

        const result = await response.json();

        // 查詢失敗
        if (!response.ok) {
            message.textContent = result.message;
            return;
        }

        message.textContent = "查詢成功！";

        // 建立繳費紀錄表格
        let html = `
            <table border="1" cellpadding="10">
                <thead>
                    <tr>
                        <th>付款編號</th>
                        <th>車牌號碼</th>
                        <th>付款方式</th>
                        <th>付款金額</th>
                        <th>付款狀態</th>
                        <th>交易編號</th>
                        <th>付款時間</th>
                    </tr>
                </thead>
                <tbody>
        `;

        result.data.forEach(record => {
            html += `
                <tr>
                    <td>${record.payment_id}</td>
                    <td>${record.plate_number}</td>
                    <td>${record.payment_method}</td>
                    <td>NT$ ${record.paid_amount}</td>
                    <td>${record.payment_status}</td>
                    <td>${record.transaction_no}</td>
                    <td>${record.paid_time}</td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        `;

        historyResult.innerHTML = html;

    } catch (error) {
        console.error("查詢錯誤：", error);
        message.textContent = "系統發生錯誤，請稍後再試";
    }
}