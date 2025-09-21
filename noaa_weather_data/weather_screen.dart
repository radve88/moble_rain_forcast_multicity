import 'package:flutter/material.dart';
import '../services/weather_service.dart';
import '../services/api_service.dart';

class WeatherScreen extends StatefulWidget {
  final String city;

  const WeatherScreen({super.key, required this.city});

  @override
  State<WeatherScreen> createState() => _WeatherScreenState();
}

class _WeatherScreenState extends State<WeatherScreen> {
  final WeatherService _weatherService = WeatherService();
  final MLApiService _mlService = MLApiService();

  Map<String, dynamic>? _weatherData;
  String? _prediction;

  @override
  void initState() {
    super.initState();
    _loadWeather();
  }

  Future<void> _loadWeather() async {
    try {
      final data = await _weatherService.getWeather(widget.city);
      setState(() {
        _weatherData = data;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error loading weather: $e")),
      );
    }
  }

  Future<void> _checkRainPrediction() async {
    if (_weatherData == null) return;

    try {
      // Pick features from weather API response
      final features = {
        "temp": _weatherData!["current"]["temp_c"],
        "humidity": _weatherData!["current"]["humidity"],
        "pressure": _weatherData!["current"]["pressure_mb"],
        "wind": _weatherData!["current"]["wind_kph"],
        "cloud": _weatherData!["current"]["cloud"],
      };

      final result = await _mlService.getRainPrediction(features);

      setState(() {
        _prediction = result;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Prediction error: $e")),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("Weather - ${widget.city}")),
      body: _weatherData == null
          ? const Center(child: CircularProgressIndicator())
          : Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text("Temperature: ${_weatherData!["current"]["temp_c"]} °C",
                      style: const TextStyle(fontSize: 18)),
                  Text("Humidity: ${_weatherData!["current"]["humidity"]} %",
                      style: const TextStyle(fontSize: 18)),
                  Text("Pressure: ${_weatherData!["current"]["pressure_mb"]} hPa",
                      style: const TextStyle(fontSize: 18)),
                  Text("Wind: ${_weatherData!["current"]["wind_kph"]} kph",
                      style: const TextStyle(fontSize: 18)),
                  Text("Cloud: ${_weatherData!["current"]["cloud"]} %",
                      style: const TextStyle(fontSize: 18)),

                  const SizedBox(height: 20),

                  ElevatedButton(
                    onPressed: _checkRainPrediction,
                    child: const Text("Predict Rain / No Rain"),
                  ),

                  if (_prediction != null) ...[
                    const SizedBox(height: 12),
                    Text("Prediction: $_prediction",
                        style: const TextStyle(
                            fontSize: 20, fontWeight: FontWeight.bold)),
                  ],
                ],
              ),
            ),
    );
  }
}
