import { Component, Input } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { SharedModule } from '@app/shared/shared.module';

@Component({
  selector: 'app-estate-info',
  imports: [
		SharedModule,
	],
  templateUrl: './estate-info.html',
  styleUrl: './estate-info.scss',
})
export class EstateInfo extends BaseAppComponent {
	@Input() collapsed: boolean = true;

}
