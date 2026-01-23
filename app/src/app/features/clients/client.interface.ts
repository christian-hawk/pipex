import { IObjectKeys } from "@app/shared/_general";

export interface iClient extends IObjectKeys {
	id: string;
	name: string;
	email: string;
	phone?: string;
	AUM?: number;
	risk_profile?: string;
	advisor?: string;
	last_meeting?: string;
	date_of_birth?: string;
	accounts?: number;
}
