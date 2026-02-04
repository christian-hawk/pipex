import { Component, EventEmitter, Input, OnChanges, Output, SimpleChanges } from '@angular/core';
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
export class SearchBox extends BaseAppComponent implements OnChanges {
	@Input() query: string = "kathypters@gmail.com";
	@Output() searchClick: EventEmitter<string> = new EventEmitter<string>();

	ngOnChanges(changes: SimpleChanges): void {
		this.refresh();
	}

	search() {
		this.searchClick.emit(this.query);
	}

}
