#include "safety.h"
#include "uart_protocol.h"
#include "motor_ctrl.h"
#include "main.h"

// GPIO pin for emergency button (active low)
#define ESTOP_PIN       GPIO_PIN_13
#define ESTOP_PORT      GPIOC

static bool emergency_active = false;
static uint32_t estop_button_pressed_time = 0;

void safety_init(void) {
    emergency_active = false;
}

void safety_check(void) {
    // Check heartbeat timeout
    uint32_t elapsed = HAL_GetTick() - get_last_heartbeat_ms();
    if (elapsed > HEARTBEAT_TIMEOUT_MS && !emergency_active) {
        emergency_active = true;
        motor_stop_all();
    }

    // Check emergency button (GPIO)
    if (HAL_GPIO_ReadPin(ESTOP_PORT, ESTOP_PIN) == GPIO_PIN_RESET) {
        if (!emergency_active) {
            emergency_active = true;
            motor_stop_all();
            estop_button_pressed_time = HAL_GetTick();
        }
    }
}

void safety_clear(void) {
    // Require holding button for 2 seconds to clear (prevent accidental restart)
    if (emergency_active && HAL_GetTick() - estop_button_pressed_time > 2000) {
        emergency_active = false;
    }
}

bool safety_is_emergency(void) {
    return emergency_active;
}
