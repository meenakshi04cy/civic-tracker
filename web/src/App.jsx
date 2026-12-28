import { useEffect, useState } from 'react'
import { CircleMarker, MapContainer, Popup, TileLayer, useMapEvents } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import { api } from './api'
import Login from './Login'
import ReportForm from './ReportForm'

const START = { lat: 10.85, lng: 76.27 }

function MapEvents({ onPick, onMove }) {
  const map = useMapEvents({
    click: (e) => onPick({ lat: e.latlng.lat, lng: e.latlng.lng }),
    moveend: () => onMove(map.getCenter()),
  })
  return null
}

export default function App() {
  const [center, setCenter] = useState(START)
  const [issues, setIssues] = useState([])
  const [spot, setSpot] = useState(null)
  const [loggedIn, setLoggedIn] = useState(false)

  useEffect(() => {
    api(`/issues?lat=${center.lat}&lng=${center.lng}&radius=5000`)
      .then(setIssues)
      .catch(console.error)
  }, [center])

  return (
    <main>
      <h1>India Civic Tracker</h1>
      <MapContainer center={[START.lat, START.lng]} zoom={14} style={{ height: '60vh' }}>
        <TileLayer
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="&copy; OpenStreetMap contributors"
        />
        <MapEvents onPick={setSpot} onMove={setCenter} />
        {issues.map((i) => (
          <CircleMarker key={i.id} center={[i.lat, i.lng]} radius={8}
            pathOptions={{ color: i.status === 'open' ? 'red' : 'green' }}>
            <Popup>{i.category}: {i.description}</Popup>
          </CircleMarker>
        ))}
        {spot && <CircleMarker center={[spot.lat, spot.lng]} radius={10} />}
      </MapContainer>
      {loggedIn ? <ReportForm spot={spot} /> : <Login onLogin={() => setLoggedIn(true)} />}
    </main>
  )
}