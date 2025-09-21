import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

void main() {
  runApp(const RainForecastApp());
}

class RainForecastApp extends StatelessWidget {
  const RainForecastApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Rain Forecast',
      theme: ThemeData(primarySwatch: Colors.blue),
      home: const WeatherScreen(),
    );
  }
}

class WeatherScreen extends StatefulWidget {
  const WeatherScreen({super.key});

  @override
  State<WeatherScreen> createState() => _WeatherScreenState();
}

class _WeatherScreenState extends State<WeatherScreen> {
  String? _weather;
  String? _prediction;
  String _selectedCity = "rajkot";

  // 🔹 Change this to your LAN IP if testing on mobile/emulator
  final String _backendBase = "http://127.0.0.1:5000";

  Future<void> _fetchAndPredict() async {
    final url =
        "https://api.weatherapi.com/v1/forecast.json?key=YOUR_API_KEY&q=$_selectedCity&days=1&aqi=no&alerts=no";

    try {
      final response = await http.get(Uri.parse(url));
      if (response.statusCode == 200) {
        final data = json.decode(response.body);

        setState(() {
          _weather = data["current"]["condition"]["text"];
        });

        final body = jsonEncode({
          "city": _selectedCity,
          "temp": data["current"]["temp_c"],
          "humidity": data["current"]["humidity"],
          "pressure": data["current"]["pressure_mb"],
          "wind": data["current"]["wind_kph"],
          "cloud": data["current"]["cloud"],
        });

        final predictResponse = await http.post(
          Uri.parse("$_backendBase/predict"),
          headers: {"Content-Type": "application/json"},
          body: body,
        );

        if (predictResponse.statusCode == 200) {
          final predictData = json.decode(predictResponse.body);
          setState(() {
            _prediction = predictData["prediction"];
          });
        } else {
          setState(() {
            _prediction = "Backend error: ${predictResponse.statusCode}";
          });
        }
      } else {
        setState(() {
          _weather = "Error fetching WeatherAPI data.";
        });
      }
    } catch (e) {
      setState(() {
        _weather = "Error: $e";
      });
    }
  }

  Future<void> _directForecast() async {
    try {
      final url =
          Uri.parse("$_backendBase/forecast?city=$_selectedCity&lat=22.3&lon=70.8");
      final response = await http.get(url);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        setState(() {
          _weather = "Temp: ${data['weather']['temp']}°C, "
              "Humidity: ${data['weather']['humidity']}%, "
              "Cloud: ${data['weather']['cloud']}%";
          _prediction = data["prediction"];
        });
      } else {
        setState(() {
          _prediction = "Backend error: ${response.statusCode}";
        });
      }
    } catch (e) {
      setState(() {
        _prediction = "Error: $e";
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final plotUrl = "$_backendBase/plot/$_selectedCity";

    return Scaffold(
      appBar: AppBar(title: const Text("Rain Forecast")),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: SingleChildScrollView(
          child: Column(
            children: [
              DropdownButton<String>(
                value: _selectedCity,
                items: ["rajkot", "mumbai", "delhi", "ahmedabad"]
                    .map((city) => DropdownMenuItem(
                          value: city,
                          child: Tex
