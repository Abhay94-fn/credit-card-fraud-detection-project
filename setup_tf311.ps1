$ErrorActionPreference = 'Stop'

Write-Host "[1/6] Installing Python 3.11 (user scope)..."
winget install -e --id Python.Python.3.11 --scope user --silent --accept-source-agreements --accept-package-agreements

Write-Host "[2/6] Detecting Python 3.11 executable..."
$py311 = py -0p | Select-String "3.11" | ForEach-Object {
    ($_ -replace '.*\s([A-Za-z]:\\.*python.exe).*', '$1').Trim()
} | Select-Object -First 1

if (-not $py311 -or -not (Test-Path $py311)) {
    throw "Python 3.11 not found after install. Restart terminal and run this script again."
}

Write-Host "Using: $py311"

Write-Host "[3/6] Creating virtual environment .venv311..."
& $py311 -m venv .venv311

Write-Host "[4/6] Upgrading pip..."
& .\.venv311\Scripts\python.exe -m pip install --upgrade pip

Write-Host "[5/6] Installing TensorFlow..."
& .\.venv311\Scripts\python.exe -m pip install tensorflow==2.17.1

Write-Host "[6/6] Running ANN summary check..."
$code = @'
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout

model = Sequential(name='Credit_Card_Fraud_ANN')
model.add(Dense(32, activation='relu', input_dim=30, name='Hidden_Layer_1'))
model.add(Dropout(0.20, name='Dropout_20_Percent'))
model.add(Dense(16, activation='relu', name='Hidden_Layer_2'))
model.add(Dense(1, activation='sigmoid', name='Output_Probability_Score'))
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
model.summary()
'@
& .\.venv311\Scripts\python.exe -c $code

Write-Host "Setup complete. Select .venv311 as interpreter/kernel in VS Code."
