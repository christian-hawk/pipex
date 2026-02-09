import { Injectable } from '@angular/core';
import { HouseholdApi } from './household.api';
import { iActivity, iHousehold, iHouseholdMember } from './household.interface';
import { map, Observable, tap } from 'rxjs';

export interface MembersData {
	total_aum: number;
	total_members: number;
	advisor: string;
	members: iHouseholdMember[];
}

@Injectable({
	providedIn: 'root',
})
export class HouseholdService {

	constructor(
		private api: HouseholdApi,
	) { }

	private dataToHouseholdMember(data: any): iHouseholdMember {
		return {
			client_id: data["client_id"],
			redtail_id: data["redtail_id"],
			orion_key: data["orion_key"],
			full_name: data["full_name"],
			email: data["email"],
			role: data["role"],
		};
	}
	// private dataToHousehold(data: any): iHousehold {
	// 	return {
	// 		household_id: data["household_id"],
	// 		household_name: data["household_name"],
	// 		members: data["members"].map((m: any) => this.dataToHouseholdMember(m)),
	// 		servicing_advisor: data["servicing_advisor"],
	// 		total_aum: data["total_aum"],
	// 	};
	// }
	private dataToHousehold(data: any): iHousehold {
		return {
			household_id: data["id"],
			household_name: data["name"],
			members: data["clientNames"],
			total_aum: data["netWorth"],
		};
	}
	private dataToActivity(data: any): iActivity {
		return {
			id: data["id"],
			householdId: data["householdId"],
			meetingType: data["meetingType"],
			meetingDate: data["meetingDate"],
			clientNames: data["clientNames"],
		};
	}

	public getHouseholds() {
		return this.api.getHouseholds()
			.pipe(
				map((rs: any[]) => rs.map((h: any) => this.dataToHousehold(h)))
			);
	}

	public searchByEmail(email: string): Observable<iHousehold | null> {
		return this.api.searchByEmail(email)
			.pipe( map((rs: any) => rs["data"]) )
			.pipe(
				map((rs: any[]) => rs && rs.length > 0 ? this.dataToHousehold(rs[0]) : null)
			);
	}

	public getMembersData(h: iHousehold): MembersData {
		const advisor = h.servicing_advisor;
		return {
			members: h.members,
			advisor: advisor ?? "--",
			total_aum: h.total_aum ?? 0,
			total_members: h.members.length
		};
	}

	public getActivitiesByClientId(id: string): Observable<iActivity[]> {
		return this.api.getMeetingsById(id)
			.pipe( map((rs: any) => rs["data"].map((a: any) => this.dataToActivity(a))) );
	}

	public validateRedtailActivity(activityId: string): Observable<boolean> {
		// Validate if an activity ID exists in Redtail
		return this.api.validateActivity(activityId)
			.pipe(
				map((response: any) => {
					// If we get a response with activity data, it exists
					return response && response.activity && response.activity.id;
				})
			);
	}

	public getRandomHousehold(): iHousehold {
		const mockHouseholds: iHousehold[] = [
			{
				household_id: 'hh1',
				household_name: 'The Smiths',
				members: [
					{ client_id: '1', redtail_id: 'rt1', orion_key: 'ok1', full_name: 'John Smith', email: 'john.smith@example.com', role: 'Head' },
					{ client_id: '2', redtail_id: 'rt2', orion_key: 'ok2', full_name: 'Jane Smith', email: 'jane.smith@example.com', role: 'Spouse' }
				],
				servicing_advisor: 'Alice',
				total_aum: 2000000
			},
			{
				household_id: 'hh2',
				household_name: 'The Browns',
				members: [
					{ client_id: '3', redtail_id: 'rt3', orion_key: 'ok3', full_name: 'David Brown', email: 'david.brown@example.com', role: 'Head' }
				],
				servicing_advisor: 'Bob',
				total_aum: 750000
			}
		];
		const randomIndex = Math.floor(Math.random() * mockHouseholds.length);
		return mockHouseholds[randomIndex];
	}
}
