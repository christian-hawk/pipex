import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ClientRow } from './client-row';

describe('ClientRow', () => {
  let component: ClientRow;
  let fixture: ComponentFixture<ClientRow>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ClientRow]
    })
    .compileComponents();

    fixture = TestBed.createComponent(ClientRow);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
