import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class CompassApi extends BaseApi {

	public createCompass(activityId: string): Observable<any> {
		return this.post(this.url("compass"), { activityId });
	}

	public getCompass(session_id: string): Observable<any> {
		return this.get(this.url("compass/:session_id").params({ session_id }));
	}

	public compassUpdate(session: string, data: any): Observable<any> {
		const url = this.url("compass/:session_id").params({ session_id: session });
		return this.patch(url, data);
	}

	public getAdvisors(role?: string): Observable<any> {
		let url = this.url("team-members");
		if(role) url = url.params({ role });
		return this.get(url);
	}

	public exportExcel(session_id: string): Observable<any> {
		return this.download(this.url("compass/:session_id/export/excel").params({ session_id }));
	}
	public exportWord(session_id: string): Observable<any> {
		return this.download(this.url("compass/:session_id/export/word").params({ session_id }));
	}
	public exportBoth(session_id: string): Observable<any> {
		return this.download(this.url("compass/:session_id/export/both").params({ session_id }));
	}

}
