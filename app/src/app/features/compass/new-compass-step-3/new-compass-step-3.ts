import { Component, Input, OnInit } from '@angular/core';
import { DocumentEditor } from '../document-editor/document-editor';
import { iClient } from '@app/features/clients/client.interface';
import { ClientsService } from '@app/features/clients/clients.service';
import { ClientsApi } from '@app/features/clients/clients.api';
import { BaseAppComponent } from '@app/shared/components/base-app.component';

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

	@Input() client?: iClient;

	constructor (
		private service: ClientsService,
	) { super(); }

	ngOnInit(): void {
		this.client = this.service.getRandomClient();
		this.refresh();
	}

}
