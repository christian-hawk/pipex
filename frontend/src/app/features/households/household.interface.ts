import { IObjectKeys } from "@app/shared/_general";

export interface iHouseholdMember extends IObjectKeys {
	client_id: string;
	redtail_id: string;
	orion_key: string;
	full_name: string;
	email: string;
	role: string;
}

export interface iHousehold extends IObjectKeys {
	household_id: string;
	household_name: string;
	members: iHouseholdMember[];
	servicing_advisor?: string;
	total_aum?: number | null;
}

export interface iActivity extends IObjectKeys {
	id: string;
	householdId: string;
	meetingType: string;
	meetingDate?: Date;
	clientNames?: string[];
}
