import { Injectable } from "@angular/core";
import { BaseApi } from "@services/api/base.api";
import { Observable } from "rxjs";

@Injectable()
export class AuthApi extends BaseApi {

	public getClients(): Observable<any> {
		return this.get(this.url("clients"));
	}

	public login(email: string, password: string) {
		return this.post(this.url("auth/login"), { email, password });
	}

}
