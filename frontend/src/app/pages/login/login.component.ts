import { Component, OnInit, ViewEncapsulation } from '@angular/core';
import { FormGroup } from '@angular/forms';

import { Toaster } from '@services/toaster/toaster.service';
import { SharedModule } from '@app/shared/shared.module';
import { FormService } from '@app/services/form/form.service';
import { ErrorHandler } from '@app/services/error-handler/error-handler.service';
import { environment } from '@environments/environment';

import { LoaderComponent } from '@app/shared/components/loader/loader.component';
import { Observable } from 'rxjs';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { AuthService } from '@app/services/auth/auth.service';
import { AuthApi } from '@app/services/auth/auth.api';
import { Router } from '@angular/router';

@Component({
	selector: 'login-form',
	encapsulation: ViewEncapsulation.None,
	templateUrl: './login.component.html',
	styleUrls: ['./login.component.scss'],
	standalone: true,
	imports: [
		SharedModule,
		LoaderComponent
	],
	providers: [
		AuthService, AuthApi,
	],
})
export class LoginComponent extends BaseAppComponent implements OnInit {
	public form?: FormGroup;
	public title: string = "...";

	constructor(
		private router: Router,
		public fs: FormService,
		private errorService: ErrorHandler,
		private auth: AuthService,
		private Toaster: Toaster,
	) {
		super();
	}

	ngOnInit(): void {
		this.buildForm();
		this.Toaster
			.setDestination("login-toast", false);
		this.title = environment.title;
	}

	private buildForm() {
		this.form = this.fs.Build(
			["email", "password"], ["email", "password"]
		);
	}

	public login() {
		// Validate form before submission
		if (!this.form || this.form.invalid) {
			this.form?.markAllAsTouched();
			console.log("Form invalid or not ready");
			return;
		}

		const data = this.form.value;
		console.log("login ", data);

		// Double-check we have both email and password
		if (!data.email || !data.password) {
			console.log("Missing email or password");
			return;
		}

		this.setLoading(true);
		this.auth.login(data.email, data.password)
			.then((success: boolean) => {
				if(!success) {
					this.Toaster.error("Login failed");
				} else {
					this.router.navigate(["app"]);
				}
				this.setLoading(false);
			})
			.catch((err) => {
				this.Toaster.error("Login error");
				this.setLoading(false);
			});
	}

	public simulateAdmin() {
		this.setLoading(true);
		this.auth.simulateAdmin()
			.then((success: boolean) => {
				if(!success) this.Toaster.error("login failed");
				else {
					this.router.navigate(["app"]);
				}
				this.setLoading(false);
			});
	}
	public simulateUser() {
		this.setLoading(true);
		// Simulate a standard user login
		this.auth.simulateUser()
			.then((success: boolean) => {
				if(!success) {
					// If simulateUser doesn't exist, try with test credentials
					this.form?.patchValue({
						email: 'test@evexia.com',
						password: 'test123'
					});
					this.login();
				} else {
					this.router.navigate(["app"]);
				}
				this.setLoading(false);
			})
			.catch(() => {
				// Fallback: set test credentials for manual login
				this.form?.patchValue({
					email: 'test@evexia.com',
					password: 'test123'
				});
				this.Toaster.success("Test credentials loaded. Click Sign In to continue.");
				this.setLoading(false);
			});
	}


}
