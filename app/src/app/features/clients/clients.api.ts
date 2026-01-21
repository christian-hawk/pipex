import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class ClientsApi extends BaseApi {

	public getClients(): Observable<any> {
		return this.get(this.url("/clients"));
	}

}
