import { Component, Input } from '@angular/core';
import { iClient } from '@app/features/clients/client.interface';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { ClientInfo } from "./client-info/client-info";
import { IncomeDepartment } from "./income-department/income-department";
import { EstateInfo } from './estate-info/estate-info';
import { VulnerableStatus } from './vulnerable-status/vulnerable-status';
import { TaxInfo } from './tax-info/tax-info';

@Component({
	selector: 'app-document-editor',
	imports: [
		SharedModule,
		ClientInfo,
		IncomeDepartment,
		EstateInfo,
		VulnerableStatus,
		TaxInfo,
	],
	templateUrl: './document-editor.html',
	styleUrl: './document-editor.scss',
})
export class DocumentEditor extends BaseAppComponent {
	@Input({ required: true }) client!: iClient;

	constructor(

	) { super(); }



}
