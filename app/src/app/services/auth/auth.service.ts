import { Injectable } from '@angular/core';
import { map, Observable } from 'rxjs';
import { AuthApi } from './auth.api';
import { Toaster } from '../toaster/toaster.service';
import { Store } from '../store/store.service';

interface LoginResponse {
	token: string;
	refresh_token: string;
	token_type?: string;
	expires_in?: number;
}

@Injectable({
	providedIn: 'root',
})
export class AuthService {

	constructor(
		private api: AuthApi,
		private store: Store,
		private toaster: Toaster,
	) { }

	public login(email: string, password: string): Promise<boolean> {
		return new Promise((resolve, reject) => {
			this.api.login(email, password)
				.subscribe({
					next: (rs) => {
						const token = rs.accessToken;
						if(!token) {
							resolve(false);
							return;
						}
						this.store.setToken(token);
						this.store.setLoggedUser({ email });
						if (rs.expires_in) {
							this.store.setExpiration(Math.floor(Date.now() / 1000) + rs.expires_in);
						}
						resolve(true);
					},
					error: (err) => {
						this.toaster.error("error on login!");
                        reject(err);
					},

				})
		});
	}

	public simulateAdmin(): Promise<boolean> {
		return this.login("admin@evexia.com", "admin123");
	}

	public simulateUser(): Promise<boolean> {
		return this.login("user@evexia.com", "user123");
	}

}
