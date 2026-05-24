/*
 * AQUA-X1 STM32F103 Motor Controller Firmware
 *
 * Responsibilities:
 * 1. Receive motor commands from Hi3403 over UART
 * 2. Generate PWM signals for 3 ESCs
 * 3. Read ultrasonic + ToF sensors over I2C/GPIO
 * 4. Safety monitoring (heartbeat timeout, emergency button)
 * 5. Report sensor data back to Hi3403 over UART
 */
#include "main.h"
#include "uart_protocol.h"
#include "motor_ctrl.h"
#include "sensor_acquisition.h"
#include "safety.h"

UART_HandleTypeDef huart2;
TIM_HandleTypeDef htim3;

static uint8_t rx_buffer[PROTOCOL_PACKET_LEN];
static motor_command_t motor_cmd;

int main(void) {
    // HAL, clock, GPIO init (CubeMX generated)
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_USART2_UART_Init();
    MX_TIM3_Init();

    // Initialize subsystems
    uart_protocol_init();
    motor_ctrl_init();
    sensor_acquisition_init();
    safety_init();

    // Start UART receive in interrupt mode
    HAL_UART_Receive_IT(&huart2, rx_buffer, PROTOCOL_PACKET_LEN);

    // Main loop
    while (1) {
        // Safety checks (heartbeat, E-stop button)
        safety_check();

        // Read sensors every 100ms
        static uint32_t last_sensor_read = 0;
        if (HAL_GetTick() - last_sensor_read > 100) {
            sensor_read_all();
            sensor_send_to_host(&huart2);
            last_sensor_read = HAL_GetTick();
        }

        // Motor PWM update
        motor_update();
    }
}

// UART receive complete callback
void HAL_UART_RxCpltCallback(UART_HandleTypeDef* huart) {
    if (huart->Instance == USART2) {
        // Validate and parse received packet
        if (uart_validate_packet(rx_buffer, PROTOCOL_PACKET_LEN)) {
            uart_parse_command(rx_buffer, &motor_cmd);

            // Apply motor commands or emergency stop
            if (motor_cmd.emergency_stop || safety_is_emergency()) {
                motor_stop_all();
            } else {
                motor_set_thrust(1, motor_cmd.t1_thrust);
                motor_set_thrust(2, motor_cmd.t2_thrust);
                motor_set_thrust(3, motor_cmd.t3_thrust);
            }
        }

        // Restart receive for next packet
        HAL_UART_Receive_IT(&huart2, rx_buffer, PROTOCOL_PACKET_LEN);
    }
}

// System clock configuration (CubeMX generated stub)
void SystemClock_Config(void) {
    RCC_OscInitTypeDef RCC_OscInitStruct = {0};
    RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

    RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    RCC_OscInitStruct.HSEState = RCC_HSE_ON;
    RCC_OscInitStruct.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
    RCC_OscInitStruct.HSIState = RCC_HSI_ON;
    RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
    RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
    RCC_OscInitStruct.PLL.PLLMUL = RCC_PLL_MUL9;  // 72MHz
    HAL_RCC_OscConfig(&RCC_OscInitStruct);

    RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK
                                | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
    RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
    RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
    RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
    HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2);
}

// Error handler
void Error_Handler(void) {
    motor_stop_all();
    __disable_irq();
    while (1) {}
}
