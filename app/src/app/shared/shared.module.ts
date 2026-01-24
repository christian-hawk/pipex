import { importProvidersFrom, NgModule } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms'; 
import { CommonModule, DatePipe } from '@angular/common';
import { RouterModule } from '@angular/router';
import { HTTP_INTERCEPTORS, provideHttpClient, withInterceptorsFromDi } from '@angular/common/http';

// services:
import { ApiService } from '@services/api/api.service';
import { FormService } from '@app/services/form/form.service';
import { LayoutService } from '@app/services/layout/layout.service';

import { ApiManager } from '@services/api/api-manager.service';
import { ApiInterceptor } from '@services/api/api.interceptor';
import { ErrorHandler } from '@services/error-handler/error-handler.service';

// primeNG:
import { CardModule } from 'primeng/card';
import { DialogService, DynamicDialogModule } from 'primeng/dynamicdialog';

// components:
import { ActiveBulletComponent } from './components/active-bullet/active-bullet.component';
import { AppCardComponent } from './components/app-card/app-card.component';
import { AppWindowComponent } from './components/app-window/app-window.component';
import { LoaderComponent } from './components/loader/loader.component';

// form components:
import { InputComponent } from './components/forms/input/input.component';
import { ButtonComponent } from './components/forms/button/button.component';
import { SelectComponent } from './components/forms/select/select.component';
import { ToastModule } from 'primeng/toast';
import { TextComponent } from './components/forms/text/text.component';
import { CheckboxComponent } from './components/forms/checkbox/checkbox.component';
import { FontAwesomeSharedModule } from '../services/layout/font-awesome.module';
import { SwitcherComponent } from './components/forms/switcher/switcher.component';
import { BadgeComponent } from './components/badge/badge.component';

const imports = [
	CommonModule,
	DynamicDialogModule,
	FormsModule,
	ReactiveFormsModule,
	RouterModule,

	ActiveBulletComponent,
	AppCardComponent,
	AppWindowComponent,
	BadgeComponent,
	LoaderComponent,

	ButtonComponent,
	CheckboxComponent,
	InputComponent,
	SelectComponent,
	SwitcherComponent,
	TextComponent,

	CardModule,
	ToastModule,
	FontAwesomeSharedModule,
];

@NgModule({
	imports,
	declarations: [
	],
	providers: [
		ApiService,
		ApiManager,
		DatePipe,
		DialogService,
		ErrorHandler,
		FormService,
		LayoutService,

		provideHttpClient(withInterceptorsFromDi()),
		{
			provide: HTTP_INTERCEPTORS,
			useClass: ApiInterceptor,
			multi: true,
		},
	],
	exports: imports
})
export class SharedModule {
}
