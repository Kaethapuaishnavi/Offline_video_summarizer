const apiBase = window.location.origin;

const urlInput = document.getElementById("url-input");
const summarizeBtn = document.getElementById("summarize-btn");
const statusEl = document.getElementById("status");
const summaryEl = document.getElementById("summary");
const transcriptEl = document.getElementById("transcript");
const diarizationEl = document.getElementById("diarization");
const diarizationCheckbox = document.getElementById("diarization-checkbox");

summarizeBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) {
    alert("Please paste a YouTube URL.");
    return;
  }

  summarizeBtn.disabled = true;
  statusEl.textContent = "Processing video... This may take a few minutes.";
  summaryEl.textContent = "";
  transcriptEl.textContent = "";
  diarizationEl.textContent = "";

  try {
    const resp = await fetch(`${apiBase}/summarize`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        youtube_url: url,
        enable_diarization: diarizationCheckbox.checked,
      }),
    });

    if (!resp.ok) {
      const errData = await resp.json();
      throw new Error(errData.detail || "Something went wrong.");
    }

    const data = await resp.json();
    summaryEl.textContent = data.summary || "(empty summary)";
    transcriptEl.textContent = data.transcript || "(empty transcript)";

    if (data.diarized_segments && data.diarized_segments.length > 0) {
      const lines = data.diarized_segments.map(seg =>
        `[${seg.start.toFixed(1)} - ${seg.end.toFixed(1)}] ${seg.speaker}: ${seg.text}`
      );
      diarizationEl.textContent = lines.join("\n");
    } else {
      diarizationEl.textContent = "(Diarization disabled or unavailable)";
    }

    statusEl.textContent = `Done. Processed in ${data.chunks_used} chunk(s).`;
  } catch (err) {
    console.error(err);
    statusEl.textContent = `Error: ${err.message}`;
  } finally {
    summarizeBtn.disabled = false;
  }
});
