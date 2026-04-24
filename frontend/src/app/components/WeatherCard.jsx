import { CloudRain, Thermometer, Droplets, Wind } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { useLanguage } from "./LanguageProvider";












export function WeatherCard({ data }) {
  const { t } = useLanguage();

  return (
    <Card className="shadow-lg border-green-200">
      <CardHeader>
        <CardTitle className="text-[#14532D] flex items-center gap-2">
          <CloudRain className="w-5 h-5 text-[#16A34A]" />
          {t.weatherInfo}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-[#F0FDF4] p-4 rounded-xl border border-green-100">
            <div className="flex items-center gap-2 mb-2">
              <Thermometer className="w-5 h-5 text-orange-500" />
              <span className="text-sm text-[#14532D]">{t.temperature}</span>
            </div>
            <p className="text-2xl text-[#16A34A]">{data.temperature}°C</p>
          </div>
          
          <div className="bg-[#F0FDF4] p-4 rounded-xl border border-green-100">
            <div className="flex items-center gap-2 mb-2">
              <Droplets className="w-5 h-5 text-blue-500" />
              <span className="text-sm text-[#14532D]">{t.humidity}</span>
            </div>
            <p className="text-2xl text-[#16A34A]">{data.humidity}%</p>
          </div>
          
          <div className="bg-[#F0FDF4] p-4 rounded-xl border border-green-100">
            <div className="flex items-center gap-2 mb-2">
              <CloudRain className="w-5 h-5 text-blue-600" />
              <span className="text-sm text-[#14532D]">{t.rainfall}</span>
            </div>
            <p className="text-2xl text-[#16A34A]">{data.rainfall} mm</p>
          </div>
          
          <div className="bg-[#F0FDF4] p-4 rounded-xl border border-green-100">
            <div className="flex items-center gap-2 mb-2">
              <Wind className="w-5 h-5 text-gray-500" />
              <span className="text-sm text-[#14532D]">{t.windSpeed}</span>
            </div>
            <p className="text-2xl text-[#16A34A]">{data.windSpeed} km/h</p>
          </div>
        </div>
      </CardContent>
    </Card>);

}