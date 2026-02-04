import { Component, Input, OnInit } from '@angular/core';
import { DocumentEditor } from '../document-editor/document-editor';
import { ClientsService } from '@app/features/clients/clients.service';
import { ClientsApi } from '@app/features/clients/clients.api';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { iCompass } from '../compass.interface';

@Component({
	selector: 'app-new-compass-step-3',
	imports: [
		DocumentEditor,
	],
	providers: [
		ClientsService, ClientsApi,
	],
	templateUrl: './new-compass-step-3.html',
	styleUrl: './new-compass-step-3.scss',
})
export class NewCompassStep3 extends BaseAppComponent implements OnInit {
	@Input({ required: true }) compass!: iCompass;

	constructor (
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.refresh();
	}

}
