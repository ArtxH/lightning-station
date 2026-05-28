const CENTER = [18.473688, -69.913685];

const MAP_RADIUS_METERS = 40000;

const DR_BOUNDS = [
    [17.5, -72.0],
    [19.95, -68.0]
];

const map = L.map('map', {
    maxBounds: DR_BOUNDS,
    maxBoundsViscosity: 1.0,
    minZoom: 7,
    maxZoom: 20
}).setView(CENTER, 9);

L.tileLayer(
    'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
    {
        attribution: '&copy; OpenStreetMap',
        noWrap: true
    }
).addTo(map);


// Installation marker
L.marker(CENTER).addTo(map);


// Detection radius
L.circle(CENTER, {

    radius: MAP_RADIUS_METERS,

    color: '#4fc3f7',

    fillColor: '#4fc3f7',

    fillOpacity: 0.08,

    weight: 2

}).addTo(map);


const table = document.getElementById('table');

let strikeCount = 0;


// Add strike event visually
function addEvent(event) {

    if (event.type !== 'lightning')
        return;

    strikeCount++;

    document.getElementById('counter').innerText =
        strikeCount;

    document.getElementById('battery').innerText =
        `Battery: ${event.battery}V`;

    // Random radial placement
    // AS3935 provides distance only

    const angle = Math.random() * Math.PI * 2;

    const distanceDegrees =
        event.distance_km / 111;

    const lat =
        CENTER[0] +
        distanceDegrees * Math.cos(angle);

    const lon =
        CENTER[1] +
        distanceDegrees * Math.sin(angle);

    // Lightning point
    const strike = L.circleMarker([lat, lon], {

        radius: 8,

        color: '#ffca28',

        fillColor: '#ffca28',

        fillOpacity: 0.8,

        weight: 2

    }).addTo(map);

    // Expanding ring effect
    const ring = L.circle([lat, lon], {
        radius: 100,
        color: '#ffca28',
        fillOpacity: 0,
        weight: 2
    }).addTo(map);

    const animationStart = performance.now();
    const animationDuration = 2000;
    const maxRadius = 5000;

    function animateRing(time) {
        const elapsed = time - animationStart;
        const progress = Math.min(elapsed / animationDuration, 1);
        ring.setRadius(100 + progress * (maxRadius - 100));

        if (progress < 1) {
            requestAnimationFrame(animateRing);
        } else {
            map.removeLayer(ring);
        }
    }

    requestAnimationFrame(animateRing);

    // Remove old markers eventually
    setTimeout(() => {
        map.removeLayer(strike);
    }, 60000);

    // Add table row
    const row = document.createElement('tr');

    row.innerHTML = `
        <td>${new Date(event.timestamp * 1000).toLocaleString()}</td>
        <td>${event.distance_km} km</td>
        <td>${event.energy}</td>
    `;

    table.prepend(row);

    // Limit table rows
    while (table.rows.length > 50) {

        table.deleteRow(-1);
    }
}


// Load stored events
async function loadHistory() {

    try {

        const response =
            await fetch('/api/lightning');

        const events =
            await response.json();

        events.reverse().forEach(addEvent);

    } catch (err) {

        console.error(err);
    }
}


// Manual OTA button
async function checkUpdate() {

    try {

        alert('Checking for firmware update...');

        await fetch('/api/update');

    } catch (err) {

        alert('Update failed');

        console.error(err);
    }
}


// Load history initially
loadHistory();


// WebSocket realtime updates
const ws =
    new WebSocket(
        `ws://${location.host}/ws`
    );


ws.onopen = () => {

    console.log('WebSocket connected');
};


ws.onmessage = (msg) => {

    const event =
        JSON.parse(msg.data);

    addEvent(event);
};


ws.onclose = () => {

    console.log('WebSocket disconnected');

    // Simple reconnect logic
    setTimeout(() => {

        location.reload();

    }, 3000);
};