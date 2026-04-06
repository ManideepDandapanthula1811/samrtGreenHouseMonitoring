import React, { useState } from "react";
import axios from "axios";
import IoTDashboard from "./IoTDashboard";

const Detection = () => {
  const [result, setResult] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);

  const handleUpload = async (file) => {
    const formData = new FormData();
    formData.append("image", file);

    try {
      const res = await axios.post("http://127.0.0.1:5000/predict", formData);
      setResult(res.data);
    } catch (err) {
      console.error(err);
      alert("Backend error");
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setImagePreview(URL.createObjectURL(file));
    handleUpload(file);
  };

  const handleSampleClick = async (path) => {
    const response = await fetch(path);
    const blob = await response.blob();
    const file = new File([blob], "sample.jpg");

    setImagePreview(path);
    handleUpload(file);
  };

  return (
    <div
      style={{
        padding: 20,
        fontFamily: "Arial",
        background: "#eef2f3",
        minHeight: "100vh",
      }}
    >
      <h1 style={{ textAlign: "center" }}>
        🌱 Smart Greenhouse Monitoring System
      </h1>

      {/* ================= Upload Section ================= */}
      <div
        style={{
          marginTop: 20,
          padding: 20,
          background: "white",
          borderRadius: 12,
          boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
          textAlign: "center",
        }}
      >
        {/* Hidden Input */}
        <input
          type="file"
          id="fileUpload"
          style={{ display: "none" }}
          onChange={handleFileChange}
        />

        {/* Styled Upload Button */}
        <label
          htmlFor="fileUpload"
          style={uploadBtn}
          onMouseOver={(e) => (e.target.style.opacity = "0.85")}
          onMouseOut={(e) => (e.target.style.opacity = "1")}
        >
          📤 Upload Leaf Image
        </label>

        <h3 style={{ marginTop: 25 }}>Or Choose Sample</h3>

        {/* Sample Images */}
        <div
          style={{
            display: "flex",
            gap: 12,
            flexWrap: "wrap",
            justifyContent: "center",
          }}
        >
          {[
            "sample1.jpg","sample2.jpg","sample3.jpg","sample4.jpg",
            "sample5.jpg","sample6.jpg","sample7.jpg","sample8.jpg",
            "sample9.jpg","sample10.jpg"
          ].map((img) => (
            <img
              key={img}
              src={`/sample-images/${img}`}
              alt=""
              width={130}
              style={{
                cursor: "pointer",
                border: "2px solid #ccc",
                borderRadius: 10,
                transition: "0.3s",
              }}
              onMouseOver={(e) => (e.target.style.transform = "scale(1.08)")}
              onMouseOut={(e) => (e.target.style.transform = "scale(1)")}
              onClick={() =>
                handleSampleClick(`/sample-images/${img}`)
              }
            />
          ))}
        </div>
      </div>

      {/* ================= Image Preview ================= */}
      {imagePreview && (
        <div
          style={{
            marginTop: 20,
            padding: 20,
            background: "white",
            borderRadius: 12,
            textAlign: "center",
          }}
        >
          <h3>Selected Image</h3>
          <img
            src={imagePreview}
            width={260}
            alt=""
            style={{ borderRadius: 10 }}
          />
        </div>
      )}

      {/* ================= Prediction Result ================= */}
      {result && (
        <div
          style={{
            marginTop: 20,
            padding: 20,
            background: "white",
            borderRadius: 12,
          }}
        >
          <h2>Prediction Result</h2>

          <p>
            <b>Disease:</b>{" "}
            {result.confidence < 80
              ? "Uncertain (Try another image)"
              : result.class}
          </p>

          <p>
            <b>Confidence:</b> {result.confidence.toFixed(2)}%
          </p>

          <p>
            <b>Treatment:</b> {result.treatment}
          </p>

          {result.gradcam && (
            <>
              <h3>Model Focus</h3>
              <img
                src={`data:image/jpeg;base64,${result.gradcam}`}
                width={260}
                alt=""
                style={{ borderRadius: 10 }}
              />
            </>
          )}
        </div>
      )}

      {/* ================= IoT Dashboard ================= */}
      <IoTDashboard />
    </div>
  );
};

/* ================= Styled Button ================= */
const uploadBtn = {
  display: "inline-block",
  padding: "14px 28px",
  borderRadius: "14px",
  fontWeight: "bold",
  cursor: "pointer",
  background: "linear-gradient(135deg, #a8edea, #fed6e3)",
  boxShadow: "0 4px 12px rgba(0,0,0,0.15)",
  transition: "0.3s",
};

export default Detection;