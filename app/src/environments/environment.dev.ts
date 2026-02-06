import { iEnv } from "./interface";

export const environment: iEnv = {
	envName: "dev",
	dev: true,
	production: false,
	debug: true,
	api: "http://localhost:8000/api/v1/",
	// api: "https://6f59dd16-1422-46be-b97a-c845d3854f9a.mock.pstmn.io/api/v1/",
	// api: "https://dev-evexia-backend.onteammateai.com",
	title: "Evexia",
};
