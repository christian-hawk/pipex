import { Component } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-search-box',
	imports: [
		SharedModule,
	],
	templateUrl: './search-box.html',
	styleUrl: './search-box.scss',
})
export class SearchBox extends BaseAppComponent {
	public query: string = "";

}
