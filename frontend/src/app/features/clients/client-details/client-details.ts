import { ChangeDetectionStrategy, Component, Input } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';
import { iClient } from '../client.interface';

@Component({
	selector: 'app-client-details',
	imports: [
		SharedModule,
	],
	templateUrl: './client-details.html',
	styleUrl: './client-details.scss',
	changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ClientDetails extends BaseAppComponent {
	@Input() client?: iClient;

	constructor(
	) { super(); }

}
