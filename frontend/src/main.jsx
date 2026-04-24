
import { createRoot } from "react-dom/client";
import App from "./app/App.jsx";
import "./app/i18n";
import { LanguageProvider } from "./app/components/LanguageProvider";
import "./styles/index.css";

createRoot(document.getElementById("root")).render(
	<LanguageProvider>
		<App />
	</LanguageProvider>
);