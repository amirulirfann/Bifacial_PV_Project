
import math


# ==================================================
# BIFACIAL PV PERFORMANCE ASSESSMENT
# CALCULATION MODULE - BASED ON FYP EQUATIONS 3.1-3.9
# ==================================================


# 1. PV MODULE AND STC CONSTANTS
# ==================================================

RATED_POWER = 605
STC_IRRADIANCE = 1000
STC_TEMPERATURE = 25
TILT_ANGLE = 30

BIFACIALITY_FACTOR = 0.80
GAMMA_PMAX = -0.28


# 2. CORRECTION FACTORS
# ==================================================

F_SHADE = 1.0
F_CLEAN = 0.98
F_MM = 1.0

F_LID = 0.975
F_AGE = 1.0

F_DEGRAD = F_LID * F_AGE


# 3. GROUND SURFACE ALBEDO
# ==================================================

GROUND_ALBEDO = {
    "Grass": 0.15,
    "Tar / Asphalt": 0.10,
    "Silver Tarpaulin": 0.50
}


# 4. GROUND VIEW FACTOR - EQUATION 3.1
# ==================================================

def calculate_view_factor(tilt_angle=TILT_ANGLE):

    angle = math.radians(tilt_angle)

    return (1 + math.cos(angle)) / 2


# 5. REAR-SIDE IRRADIANCE - EQUATION 3.2
# ==================================================

def calculate_rear_irradiance(
    front_irradiance,
    albedo,
    view_factor
):

    return front_irradiance * albedo * view_factor


# 6. TOTAL EFFECTIVE IRRADIANCE - EQUATION 3.3
# ==================================================

def calculate_total_irradiance(
    front_irradiance,
    rear_irradiance
):

    return (
        front_irradiance
        + rear_irradiance * BIFACIALITY_FACTOR
    )


# 7. IRRADIANCE FACTOR - EQUATION 3.5
# ==================================================

def calculate_irradiance_factor(front_irradiance):

    if STC_IRRADIANCE <= 0:
        return 0

    return front_irradiance / STC_IRRADIANCE


# 8. TEMPERATURE FACTOR - EQUATION 3.6
# ==================================================

def calculate_temperature_factor(pv_temperature):

    return (
        1
        + (GAMMA_PMAX / 100)
        * (pv_temperature - STC_TEMPERATURE)
    )


# 9. ESTIMATED MAXIMUM POWER - EQUATION 3.4
# ==================================================

def calculate_maximum_power(
    irradiance_factor,
    temperature_factor
):

    return (
        RATED_POWER
        * F_MM
        * F_DEGRAD
        * temperature_factor
        * irradiance_factor
        * F_CLEAN
        * F_SHADE
    )


# 10. THEORETICAL BIFACIAL GAIN - EQUATION 3.7
# ==================================================

def calculate_theoretical_bifacial_gain(
    front_irradiance,
    rear_irradiance
):

    if front_irradiance <= 0:
        return 0

    return (
        BIFACIALITY_FACTOR
        * rear_irradiance
        / front_irradiance
    ) * 100


# 11. EXPERIMENTAL BIFACIAL GAIN
# ==================================================

def calculate_experimental_bifacial_gain(
    actual_power,
    maximum_power
):

    if maximum_power <= 0:
        return 0

    return (
        (actual_power - maximum_power)
        / maximum_power
    ) * 100


# 12. MODEL OUTPUT POWER
# ==================================================

def calculate_model_power(
    total_irradiance,
    temperature_factor
):

    return (
        RATED_POWER
        * (total_irradiance / STC_IRRADIANCE)
        * temperature_factor
        * F_CLEAN
    )


# 13. PERCENTAGE ERROR - EQUATION 3.8
# ==================================================

def calculate_percentage_error(
    model_power,
    actual_power
):

    if actual_power == 0:
        return 0

    return abs(
    (model_power - actual_power)
    / actual_power
) * 100


# 14. NORMALISED EFFICIENCY - EQUATION 3.9
# ==================================================

def calculate_normalised_efficiency(
    power,
    front_irradiance
):

    if front_irradiance <= 0 or RATED_POWER <= 0:
        return 0

    return (
        (power / RATED_POWER)
        / (front_irradiance / STC_IRRADIANCE)
    )


# 15. COMPLETE PV PERFORMANCE CALCULATION
# ==================================================

def calculate_pv_performance(
    ground_surface,
    solar_irradiance,
    pv_temperature,
    voltage,
    current,
    module_area=None,
    reference_efficiency=None,
    measured_output_power=None
):

    # Ground albedo
    albedo = GROUND_ALBEDO.get(ground_surface, 0)

    # Equation 3.1
    view_factor = calculate_view_factor()

    # Equation 3.2
    rear_irradiance = calculate_rear_irradiance(
        solar_irradiance,
        albedo,
        view_factor
    )

    # Equation 3.3
    total_irradiance = calculate_total_irradiance(
        solar_irradiance,
        rear_irradiance
    )

    # Equation 3.5
    irradiance_factor = calculate_irradiance_factor(
        solar_irradiance
    )

    # Equation 3.6
    temperature_factor = calculate_temperature_factor(
        pv_temperature
    )

    # Equation 3.4
    maximum_power = calculate_maximum_power(
        irradiance_factor,
        temperature_factor
    )

    # Actual measured output power
    if measured_output_power is not None:
        actual_power = measured_output_power
    else:
        actual_power = voltage * current

    # Equation 3.7
    theoretical_gain = calculate_theoretical_bifacial_gain(
        solar_irradiance,
        rear_irradiance
    )

    # Experimental bifacial gain
    experimental_gain = calculate_experimental_bifacial_gain(
        actual_power,
        maximum_power
    )

    # Model output power
    model_power = calculate_model_power(
        total_irradiance,
        temperature_factor
    )

    # Equation 3.8
    percentage_error = calculate_percentage_error(
        model_power,
        actual_power
    )

    # Equation 3.9
    normalised_efficiency_actual = calculate_normalised_efficiency(
        actual_power,
        solar_irradiance
    )

    normalised_efficiency_model = calculate_normalised_efficiency(
        model_power,
        solar_irradiance
    )

    # Optional conversion efficiency.
    # This is separate from the FYP normalised efficiency.
    if module_area is not None and module_area > 0 and solar_irradiance > 0:
        pv_efficiency = (
            actual_power / (solar_irradiance * module_area)
        ) * 100
    else:
        pv_efficiency = 0

    # Results
    results = {

        "Ground Surface": ground_surface,

        "Ground Albedo": albedo,

        "View Factor": view_factor,

        "Front Irradiance (W/m2)": solar_irradiance,

        "Estimated Rear Irradiance (W/m2)": rear_irradiance,

        "Total Effective Irradiance (W/m2)": total_irradiance,

        "Irradiance Factor": irradiance_factor,

        "Temperature Factor": temperature_factor,

        "Shading Factor": F_SHADE,

        "Cleaning Factor": F_CLEAN,

        "Module Factor": F_MM,

        "LID Factor": F_LID,

        "Age Factor": F_AGE,

        "Degradation Factor": F_DEGRAD,

        "Estimated Maximum Power (W)": maximum_power,

        "PV Output Power (W)": actual_power,

        "PV Efficiency (%)": pv_efficiency,

        "Theoretical Bifacial Gain (%)": theoretical_gain,

        "Experimental Bifacial Gain (%)": experimental_gain,

        "Model Output Power (W)": model_power,

        "Percentage Error (%)": percentage_error,

        "Normalised Efficiency - Actual": normalised_efficiency_actual,

        "Normalised Efficiency - Model": normalised_efficiency_model,

        "PV Temperature (C)": pv_temperature

    }

    return results
