import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class HouseholdApi extends BaseApi {

	public getHouseholds(): Observable<any> {
		return this.get(this.url("households"));
	}

	public searchByEmail(email: string): Observable<any> {
		return this.post(this.url("households/search").queryParams({ email}), null);
	}

}
