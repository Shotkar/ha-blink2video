# Camera health dashboard

Use a native Sections dashboard. Add a section with the Home system counts (cameras, online, offline and low batteries) and bridge connectivity. Add one section per camera with a tile for Battery low, Camera offline and Reading stale, a tile for Battery voltage, a temperature tile and a Last reported tile. For a voltage trend use a native History graph card with your actual camera voltage sensor entity IDs. No third-party frontend card is required.

Example YAML for one camera (replace example IDs from Developer tools > States):

```yaml
type: vertical-stack
cards:
  - type: heading
    heading: Camera health
  - type: entities
    entities:
      - binary_sensor.example_camera_battery_low
      - binary_sensor.example_camera_camera_offline
      - binary_sensor.example_camera_reading_stale
      - sensor.example_camera_battery_voltage
      - sensor.example_camera_last_reported
  - type: history-graph
    hours_to_show: 168
    entities:
      - sensor.example_camera_battery_voltage
```

HA recorder must retain the relevant entities for historical graphs. Readings remain cached between physical camera reports.
