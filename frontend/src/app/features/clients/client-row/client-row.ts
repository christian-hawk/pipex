import { Component, Input } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { iClient } from '../client.interface';

@Component({
	selector: 'app-client-row',
	imports: [
		SharedModule,
	],
	templateUrl: './client-row.html',
	styleUrl: './client-row.scss',
})
export class ClientRow extends BaseAppComponent {
	@Input({ required: true }) client!: iClient;
}
