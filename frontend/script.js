
const form = document.getElementById("booking-form");
const message = document.getElementById("message");
const bookingsList = document.getElementById("bookings-list");
const dateInput = document.getElementById("booking_date");
const timeSelect = document.getElementById("booking_time");
const durationSelect = document.getElementById("duration");


// Mai dátum beállítása

function setMinDate() {
    const now = new Date();

    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");

    const today = `${year}-${month}-${day}`;

    dateInput.min = today;
    dateInput.value = today;
}


// Választható időpontok létrehozása

function generateTimeSlots() {
    timeSelect.innerHTML = "";

    const duration = Number(durationSelect.value);

    for (let minutes = 480; minutes + duration <= 1080; minutes += 30) {

        const hour = String(Math.floor(minutes / 60)).padStart(2, "0");
        const minute = String(minutes % 60).padStart(2, "0");

        const time = `${hour}:${minute}`;

        const option = document.createElement("option");

        option.value = time;
        option.textContent = time;

        timeSelect.appendChild(option);
    }
}


// Visszajelzés megjelenítése

function showMessage(text, success) {
    message.textContent = text;
    message.className = success ? "success" : "error";
}


// Új foglalás létrehozása

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const data = {
        owner_name: document.getElementById("owner_name").value,
        dog_name: document.getElementById("dog_name").value,
        booking_date: dateInput.value,
        booking_time: timeSelect.value,
        duration: Number(durationSelect.value)
    };

    const button = form.querySelector("button");
    button.disabled = true;

    try {
        const response = await fetch("/api/bookings", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            showMessage(result.message, true);

            form.reset();
            setMinDate();
            generateTimeSlots();

            await loadBookings();
        } else {
            showMessage(result.error || "Sikertelen foglalás!", false);
        }

    } catch (error) {
        showMessage("Nem sikerült kapcsolódni a szerverhez!", false);
    } finally {
        button.disabled = false;
    }
});


// Meglévő foglalások lekérdezése

async function loadBookings() {

    try {
        const response = await fetch("/api/bookings");

        if (!response.ok) {
            throw new Error("Lekérdezési hiba");
        }

        const bookings = await response.json();

        bookingsList.innerHTML = "";

        if (bookings.length === 0) {
            bookingsList.textContent = "Még nincs lefoglalt séta.";
            return;
        }

        bookings.forEach(function(booking) {

            const item = document.createElement("div");
            item.className = "booking-item";

            const details = document.createElement("div");

            const title = document.createElement("h3");
            title.textContent = `🐾 ${booking.dog_name}`;

            const owner = document.createElement("p");
            owner.textContent = `Gazdi: ${booking.owner_name}`;

            const date = document.createElement("p");
            date.textContent =
                `${booking.booking_date} | ${booking.booking_time}`;

            const duration = document.createElement("p");
            duration.textContent = `${booking.duration} perc`;

            details.append(title, owner, date, duration);

            const button = document.createElement("button");
            button.className = "delete-btn";
            button.textContent = "Lemondás";

            button.addEventListener("click", function() {
                deleteBooking(booking.id);
            });

            item.append(details, button);
            bookingsList.appendChild(item);
        });

    } catch (error) {
        bookingsList.textContent =
            "A foglalások jelenleg nem tölthetők be.";
    }
}


// Foglalás lemondása

async function deleteBooking(id) {

    if (!confirm("Biztosan lemondod ezt a foglalást?")) {
        return;
    }

    try {
        const response = await fetch(`/api/bookings/${id}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (response.ok) {
            showMessage(result.message, true);
            await loadBookings();
        } else {
            showMessage(result.error || "Sikertelen lemondás!", false);
        }

    } catch (error) {
        showMessage("Hiba történt a lemondás során!", false);
    }
}


// A weboldal inicializálása

durationSelect.addEventListener("change", generateTimeSlots);

setMinDate();
generateTimeSlots();
loadBookings();
