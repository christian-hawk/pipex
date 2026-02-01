import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class CompassApi extends BaseApi {

	public createCompass(data: any): Observable<any> {
		return this.post(this.url("compass-workflow/initiate"), data);
	}

	public getCompass(session_id: string): Observable<any> {
		return this.get(this.url("compass-workflow/session/:session_id").params({ session_id }));
	}

	public compassUpdate(session: string, data: any): Observable<any> {
		const url = this.url("compass-workflow/session/:session_id/fields").params({ session_id: session });
		return this.put(url, data);
	}

	public getAdvisors(): Observable<string[]> {
		return this.get(this.url("team/advisors"));
	}

}
