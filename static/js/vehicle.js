async function recognizeVehicle() {

    const plateNumber = document
        .getElementById("plate_number")
        .value;

    const vehicleType = document
        .getElementById("vehicle_type")
        .value;

    const result = document.getElementById("result");

    try {

        const response = await fetch(
            "/api/vehicle/recognize",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    plate_number: plateNumber,
                    vehicle_type: vehicleType
                })
            }
        );

        const data = await response.json();

        result.innerHTML = data.message;

        if (data.success) {

            result.style.backgroundColor = "#d4edda";

            result.innerHTML +=
                "<br>車牌：" + data.plate_number +
                "<br>車輛類型：" + data.vehicle_type +
                "<br>進場時間：" + data.entry_time;

        } else {

            result.style.backgroundColor = "#f8d7da";

        }

    } catch (error) {

        result.innerHTML = "無法連接伺服器";
        result.style.backgroundColor = "#f8d7da";

        console.error(error);
    }
}