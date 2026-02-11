import { iEnv } from "./interface";

export const environment: iEnv = {
	envName: "dev",
	dev: true,
	production: false,
	debug: true,
	// For GCP Cloud Run deployment
	api: "https://tai-evexia-backend-tn4azkj5fa-uc.a.run.app/api/v1/",
	// For local development, use: "http://localhost:8000/api/v1/",
	title: "Evexia",
};
