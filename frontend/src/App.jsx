import { useState } from "react";

function Header() {
  return (
    <header className="border-b border-white bg-[#5b2ca0] px-4 py-5 md:px-8">
      <h1 className="text-3xl font-bold tracking-wide md:text-5xl">
        Menu to CSV
      </h1>
    </header>
  );
}

function UploadBox({ selectedFile, onFileChange, onConvert }) {
  return (
    <div className="mx-auto w-full max-w-4xl rounded-[2rem] bg-[#b3b3b3] px-5 py-6 shadow-lg md:px-8 md:py-8">
      <label className="flex min-h-[190px] cursor-pointer flex-col items-center justify-center rounded-[1.75rem] border border-white/70 px-6 py-8 text-center">
        <div className="mb-4 text-5xl text-white">⇪</div>

        <p className="text-lg text-white md:text-2xl">
          Drag or upload your menu here
        </p>

        <p className="mt-2 text-sm text-white/80 md:text-base">
          Supports JPG, PNG, and PDF
        </p>

        <input
          type="file"
          accept=".jpg,.jpeg,.png,.pdf"
          onChange={onFileChange}
          className="hidden"
        />
      </label>

      {selectedFile && (
        <div className="mt-4 rounded-xl bg-white/10 px-4 py-3 text-left text-white">
          <p className="text-sm md:text-base">
            Selected file:{" "}
            <span className="font-semibold">{selectedFile.name}</span>
          </p>
        </div>
      )}

      <div className="mt-5 flex justify-end">
        <button
          onClick={onConvert}
          disabled={!selectedFile}
          className="rounded-full bg-[#d96704] px-6 py-2 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50 md:px-8 md:py-3 md:text-base"
        >
          Convert
        </button>
      </div>
    </div>
  );
}

export default function App() {
  const [selectedFile, setSelectedFile] = useState(null);

  const handleFileChange = (event) => {
    const file = event.target.files?.[0] || null;
    setSelectedFile(file);
  };

  const handleConvert = () => {
    if (!selectedFile) return;

    console.log("Ready to upload:", selectedFile);
  };

  return (
    <main className="min-h-screen bg-[#062540] text-white">
      <Header />

      <section className="mx-auto flex max-w-5xl flex-col items-center px-6 py-14 text-center md:py-24">
        <h2 className="text-3xl md:text-5xl">Convert Your Menu to CSV</h2>

        <p className="mt-6 max-w-3xl text-base leading-7 text-white/90 md:text-xl">
          We understand you needs and here is the tool you need. Convert any menu in JPG, PNG, or PDF into a CSV. This tool could save you a lot of time by stripping your menu down to bare data. With this service, get done with that analysis or creation of a new menu faster. Use this tool for free, while I do my interview.
        </p>

        <h3 className="mt-10 text-3xl md:text-5xl">Try it</h3>

        <div className="mt-8 w-full">
          <UploadBox
            selectedFile={selectedFile}
            onFileChange={handleFileChange}
            onConvert={handleConvert}
          />
        </div>
      </section>
    </main>
  );
}