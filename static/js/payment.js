
let currentRecordId = null;


// 查詢停車費
document.getElementById("searchBtn").addEventListener("click", async function () {

    const plateNumber = document.getElementById("plateNumber").value.trim();

    const message = document.getElementById("searchMessage");
    const paymentInfo = document.getElementById("paymentInfo");
    const paymentResult = document.getElementById("paymentResult");

    // 檢查車牌是否空白
    if (!plateNumber) {
        message.textContent = "請輸入車牌號碼";
        paymentInfo.style.display = "none";
        return;
    }

    message.textContent = "查詢中...";
    paymentInfo.style.display = "none";
    paymentResult.textContent = "";
    currentRecordId = null;

    try {

        const response = await fetch("/api/payment/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                plate_number: plateNumber.toUpperCase()
            })
        });

        const result = await response.json();

        if (!result.success) {
            message.textContent = result.message;
            return;
        }

        const data = result.data;

        currentRecordId = data.record_id;

        document.getElementById("resultPlate").textContent = data.plate_number;
        document.getElementById("recordId").textContent = data.record_id;
        document.getElementById("entryTime").textContent = data.entry_time;
        document.getElementById("amount").textContent = data.amount;

        message.textContent = "查詢成功！";
        paymentInfo.style.display = "block";

    } catch (error) {

        message.textContent = "系統連線失敗，請稍後再試";
        console.error(error);

    }

});


// 確認付款
document.getElementById("payBtn").addEventListener("click", async function () {

    const paymentResult = document.getElementById("paymentResult");

    if (!currentRecordId) {
        paymentResult.textContent = "請先查詢停車費";
        return;
    }

    const paymentMethod = document.querySelector(
        'input[name="paymentMethod"]:checked'
    ).value;

    const confirmPay = confirm("確定要進行模擬付款嗎？");

    if (!confirmPay) {
        return;
    }

    paymentResult.textContent = "付款處理中...";

    try {

        const response = await fetch("/api/payment/pay", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                record_id: currentRecordId,
                payment_method: paymentMethod
            })
        });

        const result = await response.json();

        if (!result.success) {
            paymentResult.textContent = result.message;
            return;
        }

        const data = result.data;

        paymentResult.innerHTML = `
            <hr>
            <h2>付款成功！</h2>
            <p>交易編號：${data.transaction_no}</p>
            <p>付款方式：${data.payment_method}</p>
            <p>付款金額：NT$ ${data.paid_amount}</p>
            <p>付款時間：${data.paid_time}</p>
        `;

        document.getElementById("paymentInfo").style.display = "none";
        document.getElementById("searchMessage").textContent = "已完成付款";

        currentRecordId = null;

    } catch (error) {

        paymentResult.textContent = "付款連線失敗，請稍後再試";
        console.error(error);

    }

});
