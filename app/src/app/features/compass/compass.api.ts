import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class CompassApi extends BaseApi {

	public createCompass(data: any): Observable<any> {
		return this.post(this.url("/compass"), data);
	}

}
