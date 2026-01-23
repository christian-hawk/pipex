import { Component, OnInit } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { ClientList } from '../client-list/client-list';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { AppState } from '@app/app.state';

@Component({
	selector: 'app-client-page',
	imports: [
		SharedModule,
		ClientList,
	],
	templateUrl: './client-page.html',
	styleUrl: './client-page.scss',
})
export class ClientPage extends BaseAppComponent implements OnInit {
	public qtt: number = 0;
	public total_amount: number = 0;

	constructor(
		private state: AppState,
	) { super(); }

	ngOnInit(): void {
		this.state.emit("title", "Clients");
	}

	public onListLoaded(data: { qtt?: number, total_amount?: number }) {
		this.qtt = data.qtt || 0;
		this.total_amount = data.total_amount || 0;
	}

	public onClientSelected(client: any) {
		console.log(client);
	}

}
