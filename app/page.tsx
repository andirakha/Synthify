"use client"

import type React from "react"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { AlertCircle, Upload, Download, Loader2 } from "lucide-react"
import { Alert, AlertDescription } from "@/components/ui/alert"

export default function Home() {
  const [csvFile, setCsvFile] = useState<File | null>(null)
  const [rowCount, setRowCount] = useState<string>("")
  const [prompt, setPrompt] = useState<string>("")
  const [generatedData, setGeneratedData] = useState<string>("")
  const [summary, setSummary] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string>("")

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file && file.type === "text/csv") {
      setCsvFile(file)
      setError("")
    } else {
      setError("Please upload a valid CSV file")
      setCsvFile(null)
    }
  }

  const handleDragDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    const file = e.dataTransfer.files?.[0]
    if (file && file.type === "text/csv") {
      setCsvFile(file)
      setError("")
    } else {
      setError("Please upload a valid CSV file")
    }
  }

  const isFormValid = csvFile && rowCount && prompt && Number.parseInt(rowCount) > 0

  const handleGenerate = async () => {
    if (!isFormValid) {
      setError("Please fill in all fields with valid values")
      return
    }

    setIsLoading(true)
    setError("")
    setGeneratedData("") // Kosongkan hasil sebelumnya
    setSummary("")       // Kosongkan rangkuman sebelumnya

    // 1. Buat FormData
    const formData = new FormData()
    
    // --- PENYESUAIAN KUNCI ---
    // Sesuaikan nama field dengan yang diharapkan FastAPI
    formData.append('file', csvFile)
    formData.append('n_rows', rowCount) // Diubah dari 'row_count'
    formData.append('prompt', prompt)
    // -------------------------

    try {
      // 2. Arahkan ke URL endpoint FastAPI Anda
      // Pastikan URL ini benar (termasuk http://)
      const API_URL = "http://127.0.0.1:8000/generate-synthetic-data/"
      
      const response = await fetch(API_URL, {
        method: 'POST',
        body: formData,
        // Browser akan otomatis mengatur 'Content-Type: multipart/form-data'
      })

      if (!response.ok) {
        // Coba baca pesan error JSON dari FastAPI
        let errorMsg = `Server error: ${response.status}`
        try {
          const errorData = await response.json()
          // 'detail' adalah key default error FastAPI
          if (errorData.detail) {
            // Jika detail adalah string
            if (typeof errorData.detail === 'string') {
              errorMsg = errorData.detail
            // Jika detail adalah array (dari validasi Pydantic)
            } else if (Array.isArray(errorData.detail)) {
              errorMsg = errorData.detail.map((err:any) => `${err.loc[1]}: ${err.msg}`).join(", ")
            }
          }
        } catch (jsonError) {
          // Jika respons error bukan JSON, gunakan status text
          errorMsg = `${errorMsg} ${response.statusText}`
        }
        throw new Error(errorMsg)
      }

      // --- PENYESUAIAN KUNCI ---
      // 3. Server mengembalikan JSON, bukan teks mentah
      const data = await response.json()

      // 4. Pisahkan 'summary' dan 'csv_data' ke state Anda
      if (data.csv_data) {
        setGeneratedData(data.csv_data)
      } else {
        throw new Error("Respon API tidak berisi 'csv_data'.")
      }
      
      if (data.summary) {
        setSummary(data.summary) // Simpan rangkuman untuk ditampilkan
      }
      // -------------------------

    } catch (err) {
      // Tangani error jaringan atau error dari server
      setError(err instanceof Error ? err.message : "An unknown error occurred.")
    } finally {
      setIsLoading(false)
    }
  }

  const handleDownload = () => {
    if (!generatedData) return

    const element = document.createElement("a")
    const file = new Blob([generatedData], { type: "text/csv" })
    element.href = URL.createObjectURL(file)
    element.download = "synthify-generated-data.csv"
    document.body.appendChild(element)
    element.click()
    document.body.removeChild(element)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-4 md:p-8">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="mb-8 text-center">
          <h1 className="text-4xl md:text-5xl font-bold text-white mb-2">Synthify</h1>
          <p className="text-slate-400 text-lg">Generate synthetic data with ease</p>
        </div>

        {/* Error Alert */}
        {error && (
          <Alert className="mb-6 bg-red-500/10 border-red-500/50">
            <AlertCircle className="h-4 w-4 text-red-500" />
            <AlertDescription className="text-red-500">{error}</AlertDescription>
          </Alert>
        )}

        {/* Main Card */}
        <Card className="bg-slate-800/50 border-slate-700 shadow-2xl">
          <CardHeader className="border-b border-slate-700">
            <CardTitle className="text-white">Data Generation Workflow</CardTitle>
            <CardDescription className="text-slate-400">
              Upload your CSV, configure parameters, and generate synthetic data
            </CardDescription>
          </CardHeader>

          <CardContent className="space-y-8 pt-6">
            {/* Step 1: Upload CSV */}
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <div className="flex items-center justify-center w-8 h-8 rounded-full bg-blue-500 text-white font-semibold text-sm">
                  1
                </div>
                <Label className="text-lg font-semibold text-white">Upload CSV File</Label>
              </div>

              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDragDrop}
                className="border-2 border-dashed border-slate-600 rounded-lg p-8 text-center hover:border-blue-500 transition-colors cursor-pointer bg-slate-900/50"
              >
                <input type="file" accept=".csv" onChange={handleFileChange} className="hidden" id="csv-upload" />
                <label htmlFor="csv-upload" className="cursor-pointer block">
                  <Upload className="h-8 w-8 text-slate-400 mx-auto mb-2" />
                  <p className="text-slate-300 font-medium">
                    {csvFile ? csvFile.name : "Drag & drop your CSV here or click to browse"}
                  </p>
                  <p className="text-slate-500 text-sm mt-1">CSV files only</p>
                </label>
              </div>
            </div>

            {/* Step 2: Configure Parameters */}
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <div className="flex items-center justify-center w-8 h-8 rounded-full bg-blue-500 text-white font-semibold text-sm">
                  2
                </div>
                <Label className="text-lg font-semibold text-white">Configure Parameters</Label>
              </div>

              <div className="space-y-4">
                <div>
                  <Label htmlFor="row-count" className="text-slate-300 mb-2 block">
                    Number of Rows to Generate
                  </Label>
                  <Input
                    id="row-count"
                    type="number"
                    min="1"
                    value={rowCount}
                    onChange={(e) => setRowCount(e.target.value)}
                    placeholder="e.g., 1000"
                    className="bg-slate-900 border-slate-600 text-white placeholder-slate-500"
                  />
                </div>

                <div>
                  <Label htmlFor="prompt" className="text-slate-300 mb-2 block">
                    Data Generation Instructions
                  </Label>
                  <Textarea
                    id="prompt"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe what kind of synthetic data you want to generate based on your CSV structure..."
                    className="bg-slate-900 border-slate-600 text-white placeholder-slate-500 min-h-24 resize-none"
                  />
                </div>
              </div>
            </div>

            {/* Step 3: Generate Button */}
            <div className="flex gap-3">
              <Button
                onClick={handleGenerate}
                disabled={!isFormValid || isLoading}
                className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 h-auto"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  "Generate Data"
                )}
              </Button>
            </div>

            {/* Step 4: Generated Data Display */}
            {generatedData && (
              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className="flex items-center justify-center w-8 h-8 rounded-full bg-green-500 text-white font-semibold text-sm">
                    ✓
                  </div>
                  <Label className="text-lg font-semibold text-white">Generated Data</Label>
                </div>

                <div className="bg-slate-900/50 border border-slate-600 rounded-lg p-4">
                  <pre className="text-slate-300 text-sm overflow-auto max-h-48 font-mono whitespace-pre-wrap break-words">
                    {summary}
                  </pre>
                </div>

                <Button
                  onClick={handleDownload}
                  className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-2 h-auto"
                >
                  <Download className="h-4 w-4 mr-2" />
                  Download Synthetic Dataset
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Footer */}
        <div className="mt-8 text-center text-slate-500 text-sm">
          <p>Synthify © 2025 - Generate synthetic data with confidence</p>
        </div>
      </div>
    </main>
  )
}
