
async function queryParkingFee() {

    const plateNumber = document
        .getElementById("plate_number")
        .value.trim();

    const result = document.getElementById("result");

    if (plateNumber === "") {
        result.innerHTML = "請輸入車牌號碼";
        result.style.backgroundColor = "#f8d7da";
        return;
    }

    try {

        const response = await fetch("/api/parking/fee", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                plate_number: plateNumber
            })
        });

        const data = await response.json();

        if (data.success) {

            const parking = data.data;

            result.style.backgroundColor = "#d4edda";

            result.innerHTML = `
                <h3>停車費查詢結果</h3>

                <p>車牌號碼：${parking.plate_number}</p>

                <p>車輛類型：${parking.vehicle_type}</p>

                <p>進場時間：${parking.entry_time}</p>

                <p>查詢時間：${parking.current_time}</p>

                <p>停車時間：${parking.parking_minutes} 分鐘</p>

                <p>每小時費率：${parking.hourly_rate} 元</p>

                <hr>

                <h2>目前應繳金額：${parking.amount} 元</h2>
            `;

        } else {

            result.style.backgroundColor = "#f8d7da";

            result.innerHTML = data.message;

        }

    } catch (error) {

        result.style.backgroundColor = "#f8d7da";
        result.innerHTML = "無法連接伺服器";

        console.error(error);
    }
}
