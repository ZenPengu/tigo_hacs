"""Sensor platform for Taptap Solar Monitor."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Taptap sensors from a config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []

    # Create sensors for each device
    if coordinator.data and "devices" in coordinator.data:
        for device in coordinator.data["devices"]:
            device_addr = device["addr"]
            device_id = device.get("barcode") or device.get("id") or f"module_{device_addr}"

            # Voltage In
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "voltage_in",
                    "Voltage In",
                    UnitOfElectricPotential.VOLT,
                    SensorDeviceClass.VOLTAGE,
                    SensorStateClass.MEASUREMENT,
                    "mdi:flash",
                )
            )

            # Voltage Out
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "voltage_out",
                    "Voltage Out",
                    UnitOfElectricPotential.VOLT,
                    SensorDeviceClass.VOLTAGE,
                    SensorStateClass.MEASUREMENT,
                    "mdi:flash-outline",
                )
            )

            # Current
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "current",
                    "Current",
                    UnitOfElectricCurrent.AMPERE,
                    SensorDeviceClass.CURRENT,
                    SensorStateClass.MEASUREMENT,
                    "mdi:current-ac",
                )
            )

            # Power
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "power",
                    "Power",
                    UnitOfPower.WATT,
                    SensorDeviceClass.POWER,
                    SensorStateClass.MEASUREMENT,
                    "mdi:solar-power",
                )
            )

            # Temperature
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "temperature",
                    "Temperature",
                    UnitOfTemperature.CELSIUS,
                    SensorDeviceClass.TEMPERATURE,
                    SensorStateClass.MEASUREMENT,
                    "mdi:thermometer",
                )
            )

            # RSSI (Signal Strength)
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "rssi",
                    "Signal Strength",
                    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
                    SensorDeviceClass.SIGNAL_STRENGTH,
                    SensorStateClass.MEASUREMENT,
                    "mdi:signal",
                )
            )

            # DC-DC Duty Cycle
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "dc_dc_duty_cycle",
                    "DC-DC Duty Cycle",
                    PERCENTAGE,
                    None,
                    SensorStateClass.MEASUREMENT,
                    "mdi:gauge",
                    multiply_by=100,  # Convert to percentage
                )
            )

            # Gateway ID
            entities.append(
                TaptapSensor(
                    coordinator,
                    device_addr,
                    device_id,
                    "gateway_id",
                    "Gateway ID",
                    None,
                    None,
                    None,
                    "mdi:router-wireless",
                )
            )

    async_add_entities(entities)


class TaptapSensor(CoordinatorEntity, SensorEntity):
    """Representation of a Taptap sensor."""

    def __init__(
        self,
        coordinator,
        device_addr: int,
        device_id: str,
        sensor_type: str,
        name: str,
        unit: str | None,
        device_class: SensorDeviceClass | None,
        state_class: SensorStateClass | None,
        icon: str | None,
        multiply_by: float | None = None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)

        self._device_addr = device_addr
        self._device_id = device_id
        self._sensor_type = sensor_type
        self._multiply_by = multiply_by

        # Entity attributes
        self._attr_name = f"{device_id} {name}"
        self._attr_unique_id = f"taptap_{device_addr}_{sensor_type}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class
        self._attr_icon = icon

        # Device info
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(device_addr))},
            name=f"Tigo Module {device_id}",
            manufacturer="Tigo Energy",
            model="TAP Module",
        )

    @property
    def native_value(self):
        """Return the state of the sensor."""
        if not self.coordinator.data or "devices" not in self.coordinator.data:
            return None

        # Find our device
        for device in self.coordinator.data["devices"]:
            if device["addr"] == self._device_addr:
                value = device.get(self._sensor_type)

                if value is None:
                    return None

                # Apply multiplier if needed (e.g., for percentage)
                if self._multiply_by is not None:
                    value = value * self._multiply_by

                # Round to 2 decimal places for float values
                if isinstance(value, float):
                    return round(value, 2)

                return value

        return None

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return (
            self.coordinator.last_update_success
            and self.coordinator.data is not None
        )

    @property
    def extra_state_attributes(self):
        """Return additional state attributes."""
        if not self.coordinator.data or "devices" not in self.coordinator.data:
            return {}

        # Find our device
        for device in self.coordinator.data["devices"]:
            if device["addr"] == self._device_addr:
                attrs = {
                    "device_addr": device["addr"],
                    "gateway_id": device.get("gateway_id"),
                }

                if device.get("barcode"):
                    attrs["barcode"] = device["barcode"]

                return attrs

        return {}
