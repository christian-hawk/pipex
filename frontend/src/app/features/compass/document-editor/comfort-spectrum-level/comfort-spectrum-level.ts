import { Component, EventEmitter, Input, Output } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { SelectModule } from 'primeng/select';
import { FormsModule } from '@angular/forms';
import { FloatLabelModule } from 'primeng/floatlabel';

@Component({
	selector: 'app-comfort-spectrum-level',
	standalone: true,
	imports: [
		SharedModule,
		SelectModule,
		FloatLabelModule,
		FormsModule,
	],
	templateUrl: './comfort-spectrum-level.html',
	styleUrl: './comfort-spectrum-level.scss',
})
export class ComfortSpectrumLevel {
	@Input() currentLevel: string = "green";
	@Output() onChange: EventEmitter<any> = new EventEmitter<any>();

	levels: any[];

	selectedLevel: any;

	constructor() {
		this.levels = [
			{ name: 'Green - Comfortable', code: 'green', color: '#4CAF50' },
			{ name: 'Yellow - Monitoring', code: 'yellow', color: '#FFC107' },
			{ name: 'Red - Needs Attention', code: 'red', color: '#F44336' }
		];
	}


}
