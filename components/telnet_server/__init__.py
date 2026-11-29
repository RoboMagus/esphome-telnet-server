import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.core import ID
from esphome.components import sensor, text_sensor, uart
from esphome.const import (
    CONF_ID,
    CONF_PORT,
)

CONF_BUFFER_SIZE = "buffer_size"
# ToDo: Max number of clients
CONF_CLIENT_COUNT = "client_count"
CONF_CLIENT_IPS = "client_ips"
CONF_VERBOSE = "verbose"
CONF_DISCONNECT_DELAY = "disconnect_delay"
CONF_UARTID = "uart_id"

DEPENDENCIES = ["network"]
AUTO_LOAD = ["async_tcp", "sensor", "text_sensor", "uart"]

MULTI_CONF = True

telnet_ns = cg.esphome_ns.namespace("telnet_server")
TelnetServer = telnet_ns.class_("TelnetServer", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(TelnetServer),
        # Temporarily optional to test with write_to_clients override functionality
        cv.Optional(CONF_UARTID): cv.use_id(uart.UARTComponent),
        cv.Optional(CONF_PORT, default=23): cv.port,
        cv.Optional(CONF_BUFFER_SIZE, default=256): cv.uint16_t,
        cv.Optional(CONF_CLIENT_COUNT): sensor.sensor_schema(
            unit_of_measurement=" ",
            accuracy_decimals=0,
        ),
        cv.Optional(CONF_CLIENT_IPS): text_sensor.text_sensor_schema(),
        cv.Optional(CONF_VERBOSE, default=False): cv.boolean,
        cv.Optional(
            CONF_DISCONNECT_DELAY, default="2500ms"
        ): cv.positive_time_period_milliseconds,
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID], config[CONF_PORT])
    await cg.register_component(var, config)

    if CONF_CLIENT_COUNT in config:
        sens = await sensor.new_sensor(config[CONF_CLIENT_COUNT])
        cg.add(var.set_client_count_sensor(sens))

    if CONF_CLIENT_IPS in config:
        sens = await text_sensor.new_text_sensor(config[CONF_CLIENT_IPS])
        cg.add(var.set_client_ip_text_sensor(sens))

    cg.add(var.set_disconnect_delay(config[CONF_DISCONNECT_DELAY].total_milliseconds))

    if CONF_UARTID in config:
        uart_var = await cg.get_variable(config[CONF_UARTID])
        cg.add(var.set_uart(uart_var))

    if config.get(CONF_BUFFER_SIZE):
        cg.add_define("TELNET_SERVER_BUFFER_SIZE", config.get(CONF_BUFFER_SIZE))
    if config.get(CONF_VERBOSE):
        cg.add_define("TELNET_SERVER_VERBOSE_LOGGING")
