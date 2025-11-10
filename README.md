# AMR24-FP3-PracticalSafety

Project developed for the course of "Autonomous and Mobile Robotics" during the MSc in Artificial Intelligence and Robotics at Sapienza University of Rome, A.Y. 2024-2025.

Project developed for the course of "Robot Programming" during the MSc in Artificial Intelligence and Robotics at Sapienza University of Rome, A.Y. 2023-2024.

## Abstract

Safety-critical systems require robust control strategies to prevent violations,
especially under digital implementations where sample-and-hold mechanisms introduce inherent uncertainties. Traditional approaches rely on high sampling
frequencies to minimize safety violations, yet absolute safety remains difficult toguarantee. This project addresses this challenge by leveraging Control Barrier Functions (CBFs) and Input-to-State Safety (ISSf) to formalize safety guarantees for sample-and-hold controlled systems. The reference work proposes a
controller adjustment method that modulates sampled inputs to enforce strict safety constraints without expanding the original safe set. By integrating ISSf
principles, the introduced framework ensures forward invariance of the desired safe set, even during inter-sample periods. Additionally, we analyze both time-triggered and event-triggered sampling strategies, deriving conditions for sampling frequency and trigger mechanisms to mitigate conservatism while main-
taining safety. The effectiveness of the approach is validated through simulations of an adaptive cruise control system, demonstrating violation-free safety under varying sampling rates. This work bridges the gap between theoretical safety guarantees and practical digital implementations, offering a scalable solution for safety-critical applications in autonomous systems.

## Robustness Term

![plot](./media/robustness.jpeg)

## Trigger-based Update

![plot](./media/trigger-based%20update.jpeg)

## How to run

- Clone this repository
  - `git clone https://github.com/DIAG-Robotics-Lab/AMR24-FP3-PracticalSafety.git`
- Install the requirements
  - `pip install -r requirements.txt`
- For executing a simulation run:
  - `python ./main.py --t_end $SIMULATION_DURATION$ --dt $TIME_STEP$ --Hz $CONTROLLER_SAMPLING_FREQUENCIES$ --h $H_FUNCTION$ --interval_plots $PLOT_START$ $PLOT_END$ --output_folder $OUTPUT_FOLDER$ --gamma $GAMMA_VALUE$ --beta $SMOOTHING_FACTOR$ `

Alternatively you can use the provided notebook.ipynb by loading it on google colab or kaggle environments.
