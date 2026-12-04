# PROJECT: RF-SENTINEL — Wi-Fi Based Device-Free Occupancy Detection System

## 1. Role and objective

Act as a senior software architect, radio-frequency engineer, digital signal processing engineer, machine learning researcher and full-stack developer specializing in Integrated Sensing and Communication (ISAC).

Build a fully functional, modular research-grade software application called **RF-SENTINEL**, capable of analyzing Wi-Fi radio-wave propagation to estimate human presence, movement and occupancy inside an authorized indoor environment.

The system must use an existing Wi-Fi router or mobile hotspot as the RF transmitter and the laptop's internal Wi-Fi network adapter as the receiver.

The fundamental operating principle must be the analysis of radio-wave reflection, scattering, attenuation, multipath propagation and interference caused by human bodies and other moving objects.

## 2. Strict hardware requirements

The application must operate using only:

- The laptop's internal Wi-Fi adapter.
- The laptop's existing antennas.
- The laptop's CPU, GPU and RAM.
- An existing Wi-Fi router or mobile hotspot.

Do not require:

- External antennas.
- ESP32 or Arduino modules.
- Raspberry Pi.
- Software-defined radio hardware.
- LiDAR.
- Radar modules.
- Cameras or webcams.
- Microphones.
- External sensors.
- Additional receiving devices.
- Wearable devices or mobile phones carried by participants.

Detection must be device-free, meaning that participants do not need to carry any electronic device.

## 3. Hardware compatibility and discovery

Before implementing the sensing algorithms, build a hardware compatibility module that automatically detects:

- Operating system.
- Wi-Fi chipset manufacturer and model.
- Network adapter driver.
- Firmware version, where accessible.
- Supported wireless standards.
- Available frequency bands.
- Channel bandwidth.
- Available antenna and MIMO configurations.
- RSSI availability.
- CSI extraction compatibility.
- Actual achievable sampling frequency.

Classify the system into the following operational modes:

**Mode A — RSSI sensing**

Available on ordinary Wi-Fi adapters. Provides experimental motion detection and coarse occupancy inference.

**Mode B — CSI sensing**

Available on compatible chipsets and drivers. Provides detailed channel measurements for advanced occupancy estimation.

**Mode C — Unsupported hardware**

Clearly explain which measurements are unavailable and why.

Never fabricate CSI measurements or claim that ordinary network-monitoring APIs provide raw RF samples.

Prioritize Windows 10 and Windows 11 compatibility, while implementing a native Linux backend for advanced CSI acquisition.

## 4. RF signal acquisition engine

Implement a modular signal acquisition system capable of obtaining supported measurements such as:

- Received Signal Strength Indicator (RSSI).
- Channel State Information (CSI).
- Subcarrier amplitude.
- Subcarrier phase.
- Signal quality.
- Signal-to-noise ratio, where available.
- Channel frequency.
- Channel bandwidth.
- Packet arrival timestamps.
- Measurement sampling rate.
- Antenna-specific measurements, where available.

Support 2.4 GHz, 5 GHz and 6 GHz bands whenever the existing hardware permits.

Use an explicitly selected, authorized Wi-Fi network as the signal source.

Investigate documented sensing technologies including:

- Windows Native Wi-Fi API.
- Linux nl80211.
- Linux wireless subsystem.
- PicoScenes.
- Intel CSI Tool.
- Compatible chipset-specific CSI frameworks.

Verify all dependencies against official documentation before integration.

The software must not intercept private network payloads, collect credentials or interfere with other networks.

## 5. Mathematical RF propagation model

Implement and document the mathematical foundations of the system:

- Electromagnetic wave propagation.
- Free-space path loss.
- Multipath propagation.
- RF scattering.
- Signal attenuation.
- Fresnel zones.
- OFDM subcarrier analysis.
- MIMO channel measurements.
- Doppler effects.
- Channel impulse response.

Represent CSI measurements using the complex channel model:

H(k,t) = A(k,t) × exp(jφ(k,t))

Where:

- H represents the complex channel response.
- A represents amplitude.
- φ represents phase.
- k represents the OFDM subcarrier.
- t represents time.

Use this model to analyze measurable changes in the wireless channel rather than assuming individual reflected waves can always be isolated.

## 6. Digital signal processing engine

Develop a real-time signal processing pipeline containing:

- Timestamp synchronization.
- Missing sample detection.
- Outlier removal.
- Hampel filtering.
- Moving-average filtering.
- Butterworth filtering where appropriate.
- Baseline subtraction.
- Signal normalization.
- Phase sanitization where supported.
- Principal Component Analysis.
- Fast Fourier Transform.
- Short-Time Fourier Transform.
- Wavelet analysis.
- Sliding-window analysis.
- Temporal variance analysis.
- Subcarrier correlation.
- Doppler-spectrum analysis where supported.

Separate static environmental interference from dynamic channel changes.

Account for environmental interference caused by:

- Ceiling fans.
- Air conditioning.
- Doors and windows.
- Furniture movement.
- Router power variations.
- Network traffic fluctuations.
- Laptop movement.
- Other RF interference.

Do not classify every signal disturbance as a human.

## 7. Detection and occupancy estimation engine

Develop independent detection modules for:

### Human presence estimation

Estimate whether a calibrated room is:

- Probably empty.
- Probably occupied.
- Indeterminate.

### Motion detection

Detect significant temporal changes in the wireless channel and classify motion intensity as:

- No significant motion.
- Low motion.
- Moderate motion.
- High motion.

Do not automatically equate absence of motion with absence of people.

### Multiple-person occupancy estimation

Develop a supervised machine learning model that estimates occupancy classes:

- 0 persons.
- 1 person.
- 2 persons.
- 3 persons.
- 4 persons.
- 5 or more persons.

Treat these classes as research targets rather than guaranteed hardware capabilities.

Provide a probability distribution, confidence estimate and uncertainty status for every prediction.

Return "Unable to determine" when reliable estimation is impossible.

### Living-object detection

Investigate whether measured RF patterns can distinguish between:

- Human movement.
- Animal movement.
- Non-living moving objects.
- Environmental interference.

Treat this as an experimental classification feature requiring separately labeled and validated training data.

Never claim that RF reflections alone conclusively establish that an object is alive.

## 8. Machine learning architecture

Implement a modular machine learning pipeline using:

- NumPy.
- SciPy.
- Pandas.
- Scikit-learn.
- PyTorch, when required.

Begin with interpretable baseline models:

- Logistic Regression.
- Random Forest.
- Support Vector Machine.
- Gradient Boosting.

After validating baseline performance, investigate:

- 1D Convolutional Neural Networks.
- LSTM.
- GRU.
- Temporal Convolutional Networks.
- Lightweight Transformer models.

Extract features including:

- Mean amplitude.
- Standard deviation.
- Signal variance.
- Spectral energy.
- Spectral entropy.
- Temporal correlation.
- Subcarrier correlation.
- Frequency-domain features.
- Doppler-related features where measurable.

Compare model performance before selecting the production model.

Do not use untrained models or randomly generated predictions.

## 9. Calibration and data collection system

Implement an interactive calibration wizard.

Allow the operator to collect labeled measurements from a controlled room with informed and consenting participants.

Support calibration sessions containing:

- Empty-room baseline.
- Different known occupancy levels.
- Stationary participants.
- Moving participants.
- Different environmental conditions.
- Repeated measurements across separate sessions.

Store data with:

- Session ID.
- Timestamp.
- Ground-truth occupancy.
- Hardware configuration.
- Signal measurements.
- Sampling frequency.
- Environmental conditions.

Export datasets in CSV, NumPy or Parquet formats.

Provide facilities for training, validation, testing and recalibration.

Separate training and testing by recording session to avoid data leakage.

## 10. Real-time graphical interface

Build a professional, dark-themed scientific monitoring dashboard inspired by RF spectrum analyzers and network operations software.

Use:

**Backend**

- Python.
- FastAPI.
- WebSockets.
- SQLite.
- NumPy and SciPy.
- Scikit-learn or PyTorch.

**Frontend**

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- Plotly.js or another suitable scientific visualization library.

The dashboard must contain:

- Live occupancy estimate.
- Presence status.
- Prediction confidence.
- Motion intensity.
- Live RSSI graph.
- CSI amplitude graph.
- CSI subcarrier heatmap.
- Phase graph where supported.
- Frequency spectrum.
- Time-frequency spectrogram.
- Hardware compatibility panel.
- Calibration controls.
- Signal quality indicators.
- Recording controls.
- Event history.
- Model performance metrics.
- System health monitoring.

Any room diagram must be explicitly labeled as schematic unless spatial localization has been independently validated.

Do not display fabricated human silhouettes, coordinates, radar contacts or target locations.

## 11. Proposed project structure

Organize the repository as follows:

```
RF-SENTINEL/
├── backend/
│   ├── main.py
│   ├── acquisition/
│   │   ├── base.py
│   │   ├── hardware_detector.py
│   │   ├── windows_wifi.py
│   │   ├── linux_wifi.py
│   │   ├── rssi_reader.py
│   │   └── csi_reader.py
│   ├── dsp/
│   │   ├── filters.py
│   │   ├── preprocessing.py
│   │   ├── fft.py
│   │   ├── doppler.py
│   │   └── features.py
│   ├── detection/
│   │   ├── presence.py
│   │   ├── motion.py
│   │   ├── occupancy.py
│   │   └── uncertainty.py
│   ├── ml/
│   │   ├── dataset.py
│   │   ├── train.py
│   │   ├── evaluate.py
│   │   ├── inference.py
│   │   └── models/
│   ├── calibration/
│   ├── database/
│   ├── api/
│   └── config/
├── frontend/
│   └── src/
│       ├── components/
│       ├── dashboard/
│       ├── charts/
│       ├── calibration/
│       └── services/
├── datasets/
├── tests/
├── scripts/
├── docs/
├── requirements.txt
├── README.md
└── .gitignore
```

Modify this structure if necessary to accommodate actual hardware APIs.

## 12. Software performance requirements

The application must:

- Perform inference locally without cloud services.
- Operate continuously on an ordinary laptop.
- Use asynchronous signal acquisition.
- Avoid blocking the graphical interface.
- Use bounded data buffers.
- Detect dropped or stale measurements.
- Handle Wi-Fi disconnection gracefully.
- Automatically recover from supported temporary errors.
- Monitor CPU and RAM usage.
- Report actual sampling frequency and inference latency.
- Store raw measurements only when recording is explicitly enabled.

Simulation and dataset replay must be separate, clearly labeled operating modes.

## 13. Testing and scientific validation

Implement automated unit tests, integration tests and experimental evaluation tools.

Evaluate:

- Presence detection accuracy.
- Precision.
- Recall.
- F1 score.
- False-positive rate.
- False-negative rate.
- Confusion matrix.
- Occupancy mean absolute error.
- Prediction confidence calibration.
- Inference latency.
- Performance with stationary participants.
- Robustness to environmental changes.

Compare all machine learning models against simple statistical baselines.

Document negative results and unsupported features rather than hiding them.

## 14. Privacy and operational boundaries

Restrict the project to authorized indoor research environments with informed participants.

Do not implement covert monitoring, identity recognition, individual tracking or through-wall surveillance.

All sensing measurements, datasets and predictions must remain local by default.

Provide explicit start, stop and data deletion controls.

## 15. Development phases

Implement the software incrementally.

**Phase 00:** Hardware discovery and feasibility assessment.

**Phase 01:** Functional RSSI acquisition and live signal visualization.

**Phase 02:** Signal preprocessing and baseline calibration.

**Phase 03:** Experimental motion and presence detection.

**Phase 04:** Hardware-supported CSI integration.

**Phase 05:** Feature extraction and labeled dataset collection.

**Phase 06:** Machine learning training and evaluation.

**Phase 07:** Multiple-person occupancy estimation.

**Phase 08:** Full-stack dashboard integration.

**Phase 09:** Performance optimization and automated testing.

**Phase 10:** Documentation, experimental validation and final release.

Do not proceed to advanced detection features until the necessary hardware measurements have been verified.

## 16. Final deliverables

Generate:

1. Complete working source code.
2. Repository structure.
3. Installation instructions for Windows and Linux.
4. Dependency configuration.
5. Hardware compatibility checker.
6. Functional RF measurement engine.
7. Digital signal processing engine.
8. Calibration wizard.
9. Machine learning training pipeline.
10. Real-time dashboard.
11. Automated test suite.
12. Mathematical and scientific documentation.
13. Troubleshooting guide.
14. Hardware limitations report.
15. Research references.

## 17. Critical implementation instructions

Do not create merely a proof-of-concept graphical interface.

Do not generate random signal data and present it as real hardware measurements.

Do not invent device drivers, operating system APIs or hardware capabilities.

Do not guarantee exact person counting with a single Wi-Fi link.

Do not infer occupancy by counting connected phones or other network devices.

Every displayed live prediction must be traceable to genuine measurements and a validated algorithm.

Begin with Phase 00. Inspect the development environment, determine hardware capabilities, explain the feasible sensing modes, initialize the repository and implement the first working hardware diagnostic module.

The final objective is to build a scientifically defensible, camera-free, device-free Wi-Fi sensing research platform using the laptop's existing hardware and an ordinary Wi-Fi transmitter.
