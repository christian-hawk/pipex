import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class HouseholdApi extends BaseApi {

	public getHouseholds(): Observable<any> {
		return this.get(this.url("households"));
	}

	public searchByEmail(email: string): Observable<any> {
		return this.get(this.url("households").queryParams({ client_email: email }));
	}

	public searchById(client_id: string): Observable<any> {
		return this.post(this.url("households").queryParams({ client_id }), null);
	}

	public getMeetingsById(client_id: string): Observable<any> {
		return this.get(this.url("activities").queryParams({ client_id }));
	}

	public validateActivity(activityId: string): Observable<any> {
		// Call backend endpoint to validate if activity exists in Redtail
		return this.get(this.url(`crm/activities/${activityId}`));
	}

}
