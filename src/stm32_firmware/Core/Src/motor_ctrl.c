#include "motor_ctrl.h"
#include "main.h"

// External timer handle (configured by CubeMX)
extern TIM_HandleTypeDef htim3;

// Current thrust values (1000-2000us pulse width)
static uint16_t current_thrust[3] = {1500, 1500, 1500};

/**
 * Map thrust ratio (int8: -128 to 127) to PWM pulse width (1000-2000us).
 * 0 = stopped (1500us), -128 = full reverse (1000us), 127 = full forward (2000us)
 */
static uint16_t thrust_to_pwm(int8_t thrust) {
    // Map [-128, 127] to [1000, 2000]
    float ratio = (float)(thrust + 128) / 255.0f;
    return (uint16_t)(1000 + ratio * 1000);
}

void motor_ctrl_init(void) {
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_2);
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_3);
    motor_stop_all();
}

void motor_set_thrust(uint8_t thruster_id, int8_t thrust_ratio) {
    if (thruster_id < 1 || thruster_id > 3) return;

    uint16_t pwm_val = thrust_to_pwm(thrust_ratio);
    current_thrust[thruster_id - 1] = pwm_val;

    uint32_t channel = (thruster_id == 1) ? TIM_CHANNEL_1 :
                       (thruster_id == 2) ? TIM_CHANNEL_2 : TIM_CHANNEL_3;
    __HAL_TIM_SET_COMPARE(&htim3, channel, pwm_val);
}

void motor_stop_all(void) {
    current_thrust[0] = 1500;  // Neutral (stopped)
    current_thrust[1] = 1500;
    current_thrust[2] = 1500;

    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 1500);
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_2, 1500);
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_3, 1500);
}

void motor_update(void) {
    // Called periodically; apply any pending changes
    // Already handled in motor_set_thrust for immediate response
}
