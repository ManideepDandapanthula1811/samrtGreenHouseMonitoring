import React, { useEffect, useState } from "react";
import axios from "axios";

import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  LineElement,
  CategoryScale,
  LinearScale,
  PointElement,
  Legend,
  Tooltip
} from "chart.js";

ChartJS.register(LineElement, CategoryScale, LinearScale, PointElement, Legend, Tooltip);

const IoTDashboard = () => {
  const [data, setData] = useState(null);

  const CHANNEL_ID = "3163559";
  const READ_API_KEY = "C7FJYPZ5GXKZM72T";

  const fetchData = async () => {
    try {
      const res = await axios.get(
        `https://api.thingspeak.com/channels/${CHANNEL_ID}/feeds.json?api_key=${READ_API_KEY}&results=10`
      );

      const feeds = res.data.feeds;

      const labels = feeds.map(f =>
        new Date(f.created_at).toLocaleTimeString()
      );

      setData({
        labels,
        datasets: {
          dayTemp: feeds.map(f => Number(f.field1)),
          nightTemp: feeds.map(f => Number(f.field2)),
          light: feeds.map(f => Number(f.field3)),
          humidity: feeds.map(f => Number(f.field4)),
          soil: feeds.map(f => Number(f.field5)),
          co2: feeds.map(f => Number(f.field6)),
        },
        latest: feeds[feeds.length - 1]
      });

    } catch (error) {
      console.error("IoT Fetch Error:", error);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, []);

  if (!data) return <p>Loading IoT Data...</p>;

  return (
    <div style={{ marginTop: 30 }}>
      <h2>📊 Greenhouse Live Data</h2>

      {/* CARDS */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(3, 1fr)",
        gap: 15
      }}>
        <div style={card}>🌡️ Day Temp: {data.latest.field1} °C</div>
        <div style={card}>🌙 Night Temp: {data.latest.field2} °C</div>
        <div style={card}>💡 Light: {data.latest.field3}</div>
        <div style={card}>💧 Humidity: {data.latest.field4} %</div>
        <div style={card}>🌱 Soil: {data.latest.field5} %</div>
        <div style={card}>🫁 CO₂: {data.latest.field6} ppm</div>
      </div>

      {/* ADVANCED GRAPH */}
      <div style={{
        marginTop: 30,
        padding: 20,
        background: "white",
        borderRadius: 12,
        boxShadow: "0 4px 12px rgba(0,0,0,0.1)"
      }}>
        <h3>📈 Full Sensor Trends (Last 10 Readings)</h3>

        <Line
          data={{
            labels: data.labels,
            datasets: [
              {
                label: "Day Temp (°C)",
                data: data.datasets.dayTemp,
                borderColor: "red",
                tension: 0.4
              },
              {
                label: "Night Temp (°C)",
                data: data.datasets.nightTemp,
                borderColor: "orange",
                tension: 0.4
              },
              {
                label: "Light",
                data: data.datasets.light,
                borderColor: "yellow",
                tension: 0.4
              },
              {
                label: "Humidity (%)",
                data: data.datasets.humidity,
                borderColor: "blue",
                tension: 0.4
              },
              {
                label: "Soil (%)",
                data: data.datasets.soil,
                borderColor: "green",
                tension: 0.4
              },
              {
                label: "CO₂ (ppm)",
                data: data.datasets.co2,
                borderColor: "purple",
                tension: 0.4
              }
            ]
          }}
          options={{
            responsive: true,
            plugins: {
              legend: {
                position: "top"
              },
              tooltip: {
                mode: "index",
                intersect: false
              }
            },
            interaction: {
              mode: "nearest",
              axis: "x",
              intersect: false
            }
          }}
        />
      </div>

    </div>
  );
};

const card = {
  padding: 20,
  borderRadius: 12,
  textAlign: "center",
  fontWeight: "bold",
  background: "linear-gradient(135deg, #a8edea, #fed6e3)",
  boxShadow: "0 4px 10px rgba(0,0,0,0.1)"
};

export default IoTDashboard;