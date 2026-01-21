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
})
export class LoginComponent extends BaseAppComponent implements OnInit {
	public form?: FormGroup;
	public title: string = "...";

	constructor(
		public fs: FormService,
		private errorService: ErrorHandler,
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


}
