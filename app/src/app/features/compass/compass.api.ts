import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class CompassApi extends BaseApi {

	public createCompass(activityId: string): Observable<any> {
		return this.post(this.url("compass"), { activityId });
	}

	public getCompass(session_id: string): Observable<any> {
		return this.get(this.url("compass/session/:session_id").params({ session_id }));
	}

	public compassUpdate(session: string, data: any): Observable<any> {
		const url = this.url("compass/:session_id").params({ session_id: session });
		return this.patch(url, data);
	}
	
	public calculateFields(session_id: string): Observable<any> {
		return this.post(this.url("compass/:session_id/calculate-fields").params({ session_id }), {});
	}
	
	public exportExcel(session_id: string): Observable<Blob> {
		return this.download(this.url("compass/:session_id/export/excel").params({ session_id }));
	}

	public exportWord(session_id: string): Observable<Blob> {
		return this.download(this.url("compass/:session_id/export/word").params({ session_id }));
	}

	public exportBoth(session_id: string): Observable<Blob> {
		return this.download(this.url("compass/:session_id/export/both").params({ session_id }));
	}

	public getCompassByActivity(activityId: string): Observable<any> {
		return this.get(this.url("compass/by-activity/:activityId").params({ activityId }));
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

	// Step Functions execution endpoints
	public executeStepFunctions(params: {
		client_email?: string;
		client_id?: string;
		orion_key?: string;
		meeting_id?: string;
		skip_orion?: boolean;
		trigger_type?: string;
	}): Observable<any> {
		return this.post(this.url("compass-pipeline/create"), {
			...params,
			skip_orion: params.skip_orion ?? false,
			trigger_type: params.trigger_type ?? 'api'
		});
	}

	public getExecutionStatus(executionId: string): Observable<any> {
		return this.get(this.url("compass-pipeline/status/:executionId").params({ executionId }));
	}

	public getExecutionResult(executionId: string): Observable<any> {
		// The status endpoint returns the full result when complete
		return this.get(this.url("compass-pipeline/status/:executionId").params({ executionId }));
	}

}
